# 项目依赖基于 Python 3.10，固定 Alpine 版本避免 latest 升级 Python 后无法安装旧依赖。
FROM alpine:3.17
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
    WORKDIR="/nas-tools"
WORKDIR ${WORKDIR}

# 依赖文件来自当前构建提交，避免构建过程读取上游仓库的内容。
# 固定 Python 构建工具版本，避免 wheel 0.46.0 及以上版本要求 packaging>=24.0，
# 进而触发 pip 尝试卸载由 apk/distutils 管理的旧版 packaging 并导致构建失败。
# fast-bencode 1.1.3 未声明 Cython 构建依赖，需要在非隔离环境中复用预装的 Cython。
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
    && pip install --upgrade pip==26.1.2 setuptools==83.0.0 wheel==0.45.1 \
    && pip install cython \
    && pip install --no-build-isolation fast-bencode==1.1.3 \
    && pip install -r requirements.txt \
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
