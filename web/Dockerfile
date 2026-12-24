FROM nginx:1.28-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY public/ /usr/share/nginx/html/
# Versión en la dirección de app.js y estilo.css: así ni Cloudflare ni el móvil sirven una copia vieja.
RUN cd /usr/share/nginx/html && v="$(cat app.js estilo.css | md5sum | cut -c1-8)" && \
    find . -name index.html -exec sed -i "s/?v=VERSION/?v=$v/" {} +
