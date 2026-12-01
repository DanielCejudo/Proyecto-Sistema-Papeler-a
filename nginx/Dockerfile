FROM nginx:1.25-alpine

# Borramos la configuración por defecto y copiamos la nuestra
RUN rm /etc/nginx/conf.d/default.conf
COPY default.conf /etc/nginx/conf.d/default.conf