FROM nginxinc/nginx-unprivileged:alpine@sha256:b5047b9b76845eac124358373c6852377c52e4b05834a47647e955dd91cb8f1e

USER root

RUN apk upgrade --no-cache

# Remove the default website and configuration.
RUN rm -rf /usr/share/nginx/html \
    && mkdir -p /usr/share/nginx/html \
    && rm -f /etc/nginx/conf.d/default.conf

# Copy the application configuration.
COPY --chown=0:0 nginx/nginx.conf /etc/nginx/nginx.conf

# Copy the static frontend.
COPY --chown=0:0 frontend/ /usr/share/nginx/html/

# Ensure application files are readable but not writable
# by the unprivileged runtime user.
RUN find /usr/share/nginx/html -type d -exec chmod 755 {} + \
    && find /usr/share/nginx/html -type f -exec chmod 644 {} + \
    && chmod 644 /etc/nginx/nginx.conf

USER 101:101

EXPOSE 8080

ENTRYPOINT []

CMD ["nginx", "-g", "daemon off;"]
