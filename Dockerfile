FROM odoo:19.0
USER root
RUN pip3 install pypdf requests --break-system-packages
USER odoo