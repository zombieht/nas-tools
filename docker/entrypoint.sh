#!/bin/sh

cd "${WORKDIR}" || exit 1

if [ "${NASTOOL_AUTO_UPDATE}" = "true" ]; then
    # 镜像不包含 Git 元数据，避免容器启动时覆盖构建提交或回退到上游仓库。
    echo "容器内自动升级已停用，请拉取新版 GHCR 镜像并重新创建容器。"
fi

echo "以PUID=${PUID}，PGID=${PGID}的身份启动程序..."

if [ "${NASTOOL_VERSION}" = "lite" ]; then
    mkdir -p /.pm2
    chown -R "${PUID}":"${PGID}" "${WORKDIR}" /config /.pm2
else
    mkdir -p /.local
    mkdir -p /.pm2
    chown -R "${PUID}":"${PGID}" "${WORKDIR}" /config /usr/lib/chromium /.local /.pm2
    export PATH="${PATH}:/usr/lib/chromium"
fi
umask "${UMASK}"
exec su-exec "${PUID}":"${PGID}" "$(which dumb-init)" "$(which pm2-runtime)" start run.py -n NAStool --interpreter python3
