# VARE 执行沙箱镜像：容器内只跑 pytest，不装项目依赖，禁网执行。
# 构建：docker build -t vare-sandbox:latest -f docker/sandbox.Dockerfile .
FROM python:3.12-slim
RUN pip install --no-cache-dir pytest
WORKDIR /workspace
