# # Day 3: Nginx is the front door. It listens on ports 80/443, hands /api/ and
# # /admin/ to Gunicorn (Django), and serves the website files itself.
# FROM nginx:stable-alpine

# # Which server block to use: "http" first, then "https" once we have a certificate.
# ARG NGINX_CONF=http

# # Shared "location" rules, used by both versions
# COPY nginx/payback-locations.conf /etc/nginx/snippets/payback-locations.conf

# # Files in /etc/nginx/templates/ get ${DOMAIN} filled in when the container starts,
# # and land in /etc/nginx/conf.d/default.conf
# COPY nginx/${NGINX_CONF}.conf.template /etc/nginx/templates/default.conf.template

# # Day 3: a placeholder page. Day 4 replaces this line with the React build.
# COPY nginx/html /usr/share/nginx/html



# Nginx is the front door. It listens on ports 80/443, hands /api/ and /admin/
# to Gunicorn (Django), and serves the React build from frontend/dist, which
# docker-compose.yml shares with it at /usr/share/nginx/html.
FROM nginx:stable-alpine

# Which server block to use: "http" first, then "https" once we have a certificate.
ARG NGINX_CONF=http

# Shared "location" rules, used by both versions
COPY nginx/payback-locations.conf /etc/nginx/snippets/payback-locations.conf

# Files in /etc/nginx/templates/ get ${DOMAIN} filled in when the container starts,
# and land in /etc/nginx/conf.d/default.conf
COPY nginx/${NGINX_CONF}.conf.template /etc/nginx/templates/default.conf.template