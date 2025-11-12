"""
优化的HTTP客户端实现 - 解决流式响应阻塞问题

这个版本针对流式响应进行了优化：
1. 使用更小的chunk size减少缓冲
2. 优化超时配置适合流式场景
3. 改进错误处理
4. 添加调试日志支持
"""

import httpx
import json
from typing import Dict, Any, Optional, Iterator
from nexusai.__version__ import __version__
from nexusai.error import (
    APIError,
    AuthenticationError,
    PermissionError,
    NotFoundError,
    RateLimitError,
    APITimeoutError,
    InvalidRequestError,
    ServerError,
    NetworkError,
    ValidationError,
    StreamError,
)
from nexusai.config import config


class InternalClientOptimized:
    """
    优化的内部HTTP客户端，特别针对流式响应进行了改进。

    主要优化：
    - 减少流式读取的缓冲
    - 优化超时配置
    - 更好的错误处理
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        debug: bool = False,
    ):
        """
        初始化优化的HTTP客户端。

        Args:
            api_key: API认证密钥
            base_url: API基础URL
            timeout: 请求超时（秒）
            max_retries: 最大重试次数
            debug: 是否开启调试日志
        """
        self.api_key = api_key or config.api_key
        self.base_url = base_url or config.base_url
        self.timeout = timeout if timeout is not None else config.timeout
        self.max_retries = max_retries if max_retries is not None else config.max_retries
        self.debug = debug

        if not self.api_key:
            raise AuthenticationError(
                "API key is required. Set NEXUS_API_KEY environment variable or pass api_key parameter."
            )

        # 创建httpx客户端，针对流式优化
        transport = httpx.HTTPTransport(retries=self.max_retries)
        limits = httpx.Limits(max_connections=10, max_keepalive_connections=5)

        # 流式优化的超时配置
        timeout_config = httpx.Timeout(
            connect=5.0,      # 连接超时：5秒
            read=None,        # 读取超时：无限制（适合流式）
            write=5.0,        # 写入超时：5秒
            pool=5.0          # 连接池超时：5秒
        )

        self.client = httpx.Client(
            timeout=timeout_config,
            headers=self._default_headers(),
            transport=transport,
            limits=limits,
            follow_redirects=True,  # 自动跟随重定向
        )

    def _default_headers(self) -> Dict[str, str]:
        """生成默认请求头"""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": f"nexus-ai-python/{__version__}",
        }

    def _debug_log(self, message: str):
        """调试日志"""
        if self.debug:
            import sys
            print(f"[DEBUG] {message}", file=sys.stderr, flush=True)

    def request(
        self,
        method: str,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        发起同步HTTP请求（非流式）。

        这个方法与原版相同，没有修改。
        """
        url = f"{self.base_url}{endpoint}"

        request_headers = self._default_headers()
        if headers:
            request_headers.update(headers)

        try:
            response = self.client.request(
                method=method,
                url=url,
                json=json_data,
                headers=request_headers,
                params=params,
                **kwargs,
            )
            return self._handle_response(response)

        except httpx.TimeoutException as e:
            raise APITimeoutError(f"Request timed out after {self.timeout}s") from e
        except httpx.NetworkError as e:
            raise NetworkError(f"Network error: {str(e)}") from e
        except httpx.HTTPError as e:
            raise APIError(f"HTTP error: {str(e)}") from e

    def stream(
        self,
        method: str,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> Iterator[Dict[str, Any]]:
        """
        发起流式HTTP请求（SSE）。

        优化点：
        1. 使用较小的chunk读取，减少缓冲
        2. 手动行解析，避免iter_lines()的潜在缓冲
        3. 添加调试日志
        4. 改进错误处理
        """
        url = f"{self.base_url}{endpoint}"

        request_headers = self._default_headers()
        if headers:
            request_headers.update(headers)

        self._debug_log(f"Starting stream request to {url}")

        try:
            with self.client.stream(
                method=method,
                url=url,
                json=json_data,
                headers=request_headers,
                **kwargs,
            ) as response:
                # 检查响应状态
                self._check_response_status(response)
                self._debug_log(f"Stream response status: {response.status_code}")

                # 手动行解析，使用小chunk减少缓冲
                buffer = b""
                chunk_count = 0

                # 使用较小的chunk_size（128字节），减少缓冲延迟
                for raw_chunk in response.iter_bytes(chunk_size=128):
                    buffer += raw_chunk

                    # 处理所有完整的行
                    while b"\n" in buffer:
                        line_bytes, buffer = buffer.split(b"\n", 1)

                        try:
                            line = line_bytes.strip().decode('utf-8')
                        except UnicodeDecodeError:
                            # 跳过无法解码的行
                            continue

                        if not line:
                            continue

                        # SSE格式: "data: <json>"
                        if line.startswith("data: "):
                            data = line[6:]

                            # 检查流结束标记
                            if data == "[DONE]":
                                self._debug_log(f"Stream completed. Total chunks: {chunk_count}")
                                return

                            try:
                                chunk_count += 1
                                parsed_chunk = json.loads(data)

                                if chunk_count == 1:
                                    self._debug_log("First chunk received")
                                elif chunk_count % 10 == 0:
                                    self._debug_log(f"Chunk #{chunk_count} received")

                                yield parsed_chunk

                            except json.JSONDecodeError as e:
                                raise StreamError(
                                    f"Invalid JSON in SSE stream at chunk {chunk_count}: {data[:100]}"
                                ) from e

                # 检查是否收到任何数据
                if chunk_count == 0:
                    raise StreamError(
                        "No data received from stream. Server may not support SSE streaming."
                    )

        except httpx.TimeoutException as e:
            self._debug_log(f"Stream timeout after {chunk_count} chunks")
            raise APITimeoutError(f"Stream timed out") from e
        except httpx.NetworkError as e:
            self._debug_log(f"Network error during streaming: {str(e)}")
            raise NetworkError(
                f"Network error during streaming: {str(e)}",
                is_retryable=True,
            ) from e
        except StreamError:
            # 直接重新抛出StreamError
            raise
        except Exception as e:
            self._debug_log(f"Unexpected error during streaming: {str(e)}")
            raise StreamError(f"Unexpected error during streaming: {str(e)}") from e

    def stream_with_iter_lines(
        self,
        method: str,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> Iterator[Dict[str, Any]]:
        """
        使用iter_lines()的流式请求（原始实现）。

        保留这个方法用于对比测试。
        """
        url = f"{self.base_url}{endpoint}"

        request_headers = self._default_headers()
        if headers:
            request_headers.update(headers)

        try:
            with self.client.stream(
                method=method,
                url=url,
                json=json_data,
                headers=request_headers,
                **kwargs,
            ) as response:
                self._check_response_status(response)

                chunk_count = 0
                for line in response.iter_lines():
                    line = line.strip()
                    if not line:
                        continue

                    if line.startswith("data: "):
                        data = line[6:]

                        if data == "[DONE]":
                            break

                        try:
                            chunk_count += 1
                            yield json.loads(data)
                        except json.JSONDecodeError as e:
                            raise StreamError(
                                f"Invalid JSON in SSE stream at chunk {chunk_count}: {data[:100]}"
                            ) from e

                if chunk_count == 0:
                    raise StreamError(
                        "No data received from stream. Server may not support SSE streaming."
                    )

        except httpx.TimeoutException as e:
            raise APITimeoutError(f"Stream timed out") from e
        except httpx.NetworkError as e:
            raise NetworkError(
                f"Network error during streaming: {str(e)}",
                is_retryable=True,
            ) from e
        except StreamError:
            raise
        except Exception as e:
            raise StreamError(f"Unexpected error during streaming: {str(e)}") from e

    def _handle_response(self, response: httpx.Response) -> Dict[str, Any]:
        """处理HTTP响应并解析JSON"""
        self._check_response_status(response)

        try:
            return response.json()
        except json.JSONDecodeError:
            return {"content": response.text}

    def _check_response_status(self, response: httpx.Response) -> None:
        """
        检查响应状态码并抛出相应的异常。

        这个方法与原版相同。
        """
        if response.status_code < 400:
            return

        try:
            error_data = response.json()
            message = error_data.get("detail", response.text)
            error_code = error_data.get("error_code")
        except (json.JSONDecodeError, AttributeError):
            message = response.text or f"HTTP {response.status_code}"
            error_code = None
            error_data = None

        status_code = response.status_code

        # 映射状态码到异常类
        if status_code == 401:
            raise AuthenticationError(message, status_code, error_code, error_data)
        elif status_code == 403:
            raise PermissionError(message, status_code, error_code, error_data)
        elif status_code == 404:
            raise NotFoundError(message, status_code, error_code, error_data)
        elif status_code == 422:
            validation_errors = None
            if isinstance(error_data, dict) and "detail" in error_data:
                detail = error_data["detail"]
                if isinstance(detail, list):
                    validation_errors = detail
                    if validation_errors:
                        first_error = validation_errors[0]
                        if isinstance(first_error, dict):
                            field = ".".join(str(loc) for loc in first_error.get("loc", []))
                            msg = first_error.get("msg", "")
                            message = f"Validation error: {field}: {msg}"
            raise ValidationError(
                message,
                validation_errors=validation_errors,
                status_code=status_code,
                error_code=error_code,
                response_body=error_data,
            )
        elif status_code == 429:
            retry_after = response.headers.get("X-RateLimit-Reset")
            raise RateLimitError(
                message,
                retry_after=int(retry_after) if retry_after else None,
                status_code=status_code,
                error_code=error_code,
                response_body=error_data,
            )
        elif status_code == 400:
            raise InvalidRequestError(message, status_code, error_code, error_data)
        elif status_code >= 500:
            raise ServerError(message, status_code, error_code, error_data)
        else:
            raise APIError(message, status_code, error_code, error_data)

    def close(self) -> None:
        """关闭HTTP客户端并释放资源"""
        self.client.close()

    def __enter__(self):
        """上下文管理器入口"""
        return self

    def __exit__(self, *args):
        """上下文管理器退出"""
        self.close()
