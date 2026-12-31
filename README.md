# PyLabRobot Environment

AtomBench 的独立 PyLabRobot 虚拟运行环境（初始版本）。本项目只使用 Chatterbox 虚拟后端，不连接真实实验设备。可视化用于展示软件资源和状态，不是完整物理仿真，也不是实验安全验证器。

## 目录

- `simulator.py`：虚拟机器人初始化、可视化、基础状态验证。
- `requirements.txt`：已在 macOS ARM64 / Python 3.13.3 验证的依赖版本。
- `tests/`：无需网络端口及真实硬件的自动化测试。
- `Dockerfile`、`docker-compose.yml`：容器构建与本地启动配置。

## Python 本地运行

需要 Python 3.13 和 pip。克隆项目后，在项目根目录运行（macOS / Linux）：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python simulator.py --demo
python simulator.py --visualizer --demo --http-port 1338 --ws-port 2122
```

浏览器手动输入 `http://127.0.0.1:1338/`（不带查询参数）。保持终端运行，按 Ctrl+C 停止。若端口占用，可修改两个端口参数，并访问终端显示的 HTTP 端口。Visualizer 的页面依赖外部 CDN；网络受限时可能出现页面加载超时。

## Docker 部署

安装 Docker Engine 或 Docker Desktop（含 Compose）后，在项目根目录执行：

```bash
docker compose up --build
```

在本机访问 `http://127.0.0.1:1338/`。Compose 将 HTTP 和 WebSocket 端口仅发布到宿主机回环地址，避免直接暴露未鉴权的可视化服务。停止：

```bash
docker compose down
```

也可单独构建镜像和运行（不依赖 Compose）：

```bash
docker build -t pylabrobot-env:0.1 .
docker run --rm -it -p 127.0.0.1:1338:1338 -p 127.0.0.1:2122:2122 pylabrobot-env:0.1
```

当前 Docker 配置尚未在实际 Docker 引擎验证；初始版本不包含 CDN 静态资源离线镜像。远程部署需要经授权配置访问方式（两端口都需要连通），不能直接将未鉴权的 Visualizer 暴露到公共网络。

## 验证范围

虚拟资源初始化、Chatterbox 指令执行、软件内部状态追踪及预期状态断言。macOS 本地浏览器已验证可视化连接和资源渲染。真实设备接入、物理仿真、Axiom / Proto 接口、完整 Verifier 与 RL 后训练不在此版本范围内。
