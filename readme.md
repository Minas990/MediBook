docker compose up -d

uv sync

uv run python -m services.patient.app


to dig into db 
mysql -uclinic_user -pclinic_pass clinic_system