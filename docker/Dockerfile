# 固定 Alpine 补丁版本，使用 Python 3.12 避免可选的 _zstd 扩展缺失，并确保构建结果可复现。
FROM alpine:3.23.5
ENV LANG="C.UTF-8" \
    TZ="Asia/Shanghai" \
    NASTOOL_CONFIG="/config/config.yaml" \
    NASTOOL_AUTO_UPDATE=false \
    NASTOOL_CN_UPDATE=true \
    NASTOOL_VERSION=main \
    PS1="\u@\h:\w \$ " \
    PYPI_MIRROR="https://pypi.tuna.tsinghua.edu.cn/simple" \
    ALPINE_MIRROR="mirrors.ustc.edu.cn" \
    PUID=0 \
    PGID=0 \
    UMASK=000 \
    WORKDIR="/nas-tools" \
    VIRTUAL_ENV="/opt/nastool-venv"
ENV PATH="${VIRTUAL_ENV}/bin:${PATH}"
WORKDIR ${WORKDIR}

# 依赖文件来自当前构建提交，避免构建过程读取上游仓库的内容。
# Python 依赖安装到虚拟环境，避免修改由 apk 管理的系统 Python 包。
# 安装后验证 Flask-Compress 的压缩后端，避免容器启动后才因缺少扩展而退出。
COPY package_list.txt requirements.txt ./
RUN apk add --no-cache --virtual .build-deps libffi-dev \
    && apk add --no-cache $(cat package_list.txt) \
    && ln -sf /usr/share/zoneinfo/${TZ} /etc/localtime \
    && echo "${TZ}" > /etc/timezone \
    && ln -sf /usr/bin/python3 /usr/bin/python \
    && curl https://rclone.org/install.sh | bash \
    && if [ "$(uname -m)" = "x86_64" ]; then ARCH=amd64; elif [ "$(uname -m)" = "aarch64" ]; then ARCH=arm64; fi \
    && curl https://dl.min.io/client/mc/release/linux-${ARCH}/mc --create-dirs -o /usr/bin/mc \
    && chmod +x /usr/bin/mc \
    && python3 -m venv "${VIRTUAL_ENV}" \
    && pip install --upgrade pip==26.1.2 setuptools==80.9.0 wheel==0.47.0 \
    && pip install -r requirements.txt \
    && python -c "from flask_compress import Compress" \
    && apk del .build-deps \
    && npm install pm2 -g \
    && rm -rf /tmp/* /root/.cache /var/cache/apk/*

# 镜像内容固定为触发工作流的提交，升级时应重新拉取镜像。
COPY . .
RUN python_ver=$(python3 -V | awk '{print $2}') \
    && echo "${WORKDIR}/" > /usr/lib/python${python_ver%.*}/site-packages/nas-tools.pth \
    && echo 'fs.inotify.max_user_watches=524288' >> /etc/sysctl.conf \
    && echo 'fs.inotify.max_user_instances=524288' >> /etc/sysctl.conf
EXPOSE 3000
VOLUME ["/config"]
ENTRYPOINT ["/nas-tools/docker/entrypoint.sh"]
