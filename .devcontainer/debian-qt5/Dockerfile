# Build dependencies
FROM debian:13 AS deps

ENV DEBIAN_FRONTEND=noninteractive

COPY common/install-debian-packages.sh /tmp/install-debian-packages.sh
COPY common/build-s2geometry.sh /tmp/build-s2geometry.sh
COPY common/build-map-qml-deps.sh /tmp/build-map-qml-deps.sh
COPY common/install-clang-format.sh /tmp/install-clang-format.sh

RUN chmod +x /tmp/install-debian-packages.sh \
    && /tmp/install-debian-packages.sh qt5 \
    && rm -f /tmp/install-debian-packages.sh

RUN PIPX_HOME=/opt/pipx PIPX_BIN_DIR=/usr/local/bin \
    bash /tmp/install-clang-format.sh \
    && rm -f /tmp/install-clang-format.sh

RUN chmod +x /tmp/build-s2geometry.sh \
    && /tmp/build-s2geometry.sh \
    && ldconfig \
    && rm -f /tmp/build-s2geometry.sh

RUN chmod +x /tmp/build-map-qml-deps.sh \
    && /tmp/build-map-qml-deps.sh qt5 \
    && ldconfig \
    && rm -f /tmp/build-map-qml-deps.sh

# Cleanup
RUN apt-get purge -y \
        autoconf \
        automake \
        libtool \
        libxml2-dev \
        libxslt1-dev \
        libpcre2-dev \
        libpopt-dev \
        libgeoip-dev \
        libasound2-dev \
        libxkbcommon-dev \
        libicu-dev \
        zlib1g-dev \
        xz-utils \
        wget \
    && apt-get autoremove --purge -y \
    && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* \
    && ldconfig

# Stage 2: the delivered devcontainer
FROM scratch

ARG USERNAME=dev
ARG USER_UID=1000
ARG USER_GID=${USER_UID}

COPY --from=deps / /

RUN groupadd --gid "${USER_GID}" "${USERNAME}" \
    && useradd --uid "${USER_UID}" --gid "${USER_GID}" -m -s /bin/bash "${USERNAME}" \
    && echo "${USERNAME} ALL=(root) NOPASSWD:ALL" > "/etc/sudoers.d/${USERNAME}" \
    && chmod 0440 "/etc/sudoers.d/${USERNAME}" \
    && mkdir -p "/tmp/runtime-${USERNAME}" \
    && chown "${USERNAME}:${USERNAME}" "/tmp/runtime-${USERNAME}" \
    && chmod 0700 "/tmp/runtime-${USERNAME}"

ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    QT_X11_NO_MITSHM=1

USER ${USERNAME}
WORKDIR /workspace
