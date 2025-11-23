# Flask Web Application Deployment

Automated deployment of a Flask message board and PostgreSQL database using Ansible, Docker, and Ansible Vault.

## Quick Start

Requirements and compatibility:
- Tested on Debian-based distributions (Ubuntu, Debian, Kali). The playbooks use `apt` and Debian-style package names.
- Ansible 2.9+
- Docker engine available on the host (native install or Docker Desktop)

If you need to run this on non-Debian systems (RHEL/CentOS/Fedora), you must adapt the package tasks (`apt` → `yum`/`dnf`) and any OS-specific paths or service names.

Clone or open the project and move into the root directory:

```bash
cd ansible-webapp-project
```

Prepare vault variables (only once):

```bash
cp group_vars/all.yml.template group_vars/all.yml
nano group_vars/all.yml                # set db_name, db_user, db_password
ansible-vault encrypt group_vars/all.yml
ansible-vault edit group_vars/all.yml                # to edit in future
```

Run the playbook:

```bash
ansible-playbook -i inventory playbook.yml --ask-vault-pass --ask-become-pass
```

To run only a specific role:

```bash
ansible-playbook -i inventory playbook.yml --ask-vault-pass --ask-become-pass --tags database

ansible-playbook -i inventory playbook.yml --ask-vault-pass --ask-become-pass --tags webapp
```

## Checking the Deployment

Confirm the container is running:

```bash
docker ps | grep flask-webapp
```

Check application health:

```bash
curl http://localhost:5000/health
```

Open the application in a browser:

```text
http://localhost:5000
```

Optionally inspect the database:

```bash
sudo -u postgres psql -d webapp_db -c "\dt" -c "SELECT * FROM messages;"
```

## Project Layout

```text
ansible-webapp-project/
├── ansible.cfg
├── inventory
├── playbook.yml
├── group_vars/
│   ├── all.yml (encrypted)
│   └── all.yml.template
├── roles/
│   ├── database/
│   │   ├── tasks/main.yml
│   │   └── handlers/main.yml
│   └── webapp/
│       ├── defaults/main.yml
│       ├── tasks/main.yml
│       └── files/
│           ├── Dockerfile
│           ├── app.py
│           ├── requirements.txt
│           └── templates/index.html
└── README.md
```

## Notes on automatic restarts

The web application container is started with a Docker restart policy. By default the project now uses `unless-stopped`, which means:

- The container will restart after system reboots unless it was explicitly stopped.
- If you stop the container with `docker stop`, it will remain stopped across reboots.

To change the running container policy manually:

```bash
docker update --restart=unless-stopped flask-webapp-container
```

To prevent autostart entirely, run:

```bash
docker update --restart=no flask-webapp-container
```

