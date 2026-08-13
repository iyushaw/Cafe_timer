FROM nginx:1.27-alpine

RUN apk add --no-cache openssl bash python3

COPY nginx/nginx.conf /etc/nginx/nginx.conf
COPY nginx/setup-ca.sh /usr/local/bin/setup-ca.sh
COPY nginx/issue-client-cert.sh /usr/local/bin/issue-client-cert.sh
COPY nginx/entrypoint.sh /usr/local/bin/entrypoint.sh
COPY nginx/cert-server.py /usr/local/bin/cert-server.py
COPY scripts/recovery/reissue-certs.sh /usr/local/bin/reissue-certs.sh

RUN chmod +x /usr/local/bin/setup-ca.sh \
              /usr/local/bin/issue-client-cert.sh \
              /usr/local/bin/entrypoint.sh \
              /usr/local/bin/cert-server.py \
              /usr/local/bin/reissue-certs.sh

EXPOSE 443

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
