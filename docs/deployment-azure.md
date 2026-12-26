# Deployment on Microsoft Azure

> Release 1.0.0 was hosted this way. The current deployment is described in
> [deployment-render-neon.md](deployment-render-neon.md).

This guide puts Ankommen online at `https://<dns-name>.<region>.cloudapp.azure.com` with a free HTTPS
certificate. It uses one Ubuntu virtual machine that runs the same `docker-compose.yml` as a laptop.
Time needed: about 30 minutes.

## 1. Azure account

Sign up for **Azure for Students** at <https://azure.microsoft.com/free/students> with your university email
address. It gives a credit for 12 months without a credit card and includes free hours of small burstable VMs.

## 2. Create the virtual machine

In the Azure portal: **Create a resource → Virtual machine**.

| Field | Value |
|---|---|
| Resource group | Create new: `ankommen-rg` |
| Virtual machine name | `ankommen-vm` |
| Region | `(Europe) Spain Central` (Azure for Students only allows some regions; see Troubleshooting) |
| Image | `Ubuntu Server 24.04 LTS - x64 Gen2` |
| Size | `Standard_B2ats_v2` (free-eligible, 2 vCPUs, 1 GiB) |
| Authentication type | SSH public key; username `azureuser`; key pair name `ankommen-vm_key` |
| Public inbound ports | Allow selected ports: **SSH (22), HTTP (80), HTTPS (443)** |
| OS disk | Standard SSD, default size |

**Review + create → Create**, then **Download private key and create resource**. Keep the `.pem` file safe.

## 3. Give the VM a DNS name

Open the VM → **Overview → Public IP address** (click the address) → **Configuration** →
**DNS name label**: `ankommen-rohan` → **Save**.

The full name is shown there, for example `ankommen-rohan.spaincentral.cloudapp.azure.com`.
This guide calls it `<FQDN>`.

## 4. Connect with SSH

On macOS or Linux:

```bash
chmod 400 ~/Downloads/ankommen-vm_key.pem
ssh -i ~/Downloads/ankommen-vm_key.pem azureuser@<FQDN>
```

On Windows use the same command in PowerShell.

## 5. Install Docker and add swap space

```bash
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER
sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
exit
```

Connect again with the `ssh` command from step 4, so the Docker group membership takes effect, and check:

```bash
docker compose version
```

## 6. Get the code and configure it

```bash
git clone https://github.com/RohanSAnkad/ankommen.git
cd ankommen
cp .env.example .env
python3 -c "import secrets; print(secrets.token_urlsafe(50))"   # copy the output
nano .env
```

Change these lines in `.env` (replace `<FQDN>` with your DNS name, choose your own passwords):

```
DJANGO_SECRET_KEY=<output of the python command>
DJANGO_HTTPS=true
DJANGO_ALLOWED_HOSTS=<FQDN>,localhost,127.0.0.1
DJANGO_CSRF_TRUSTED_ORIGINS=https://<FQDN>
POSTGRES_PASSWORD=<a long random password>
SITE_ADDRESS=<FQDN>
DJANGO_SUPERUSER_PASSWORD=<admin password, keep it private>
DEMO_USER_PASSWORD=Berlin-Demo-2027
```

Save with `Ctrl+O`, `Enter`, exit with `Ctrl+X`.

## 7. Start

```bash
docker compose up -d --build
docker compose ps
docker compose logs caddy | grep -i certificate
```

After two to five minutes all three containers are `running` (web and db `healthy`) and Caddy reports
"certificate obtained successfully". Open `https://<FQDN>` in a browser and log in with the demo account.

## 8. Protect the credit

Portal → **Cost Management → Budgets → Add**: monthly budget of 20 USD with an email alert at 80%.

## 9. Updates and maintenance

```bash
cd ~/ankommen
git pull
docker compose up -d --build          # rebuilds and restarts only what changed
docker compose exec db pg_dump -U ankommen ankommen > backup-$(date +%F).sql   # manual backup
```

The containers restart automatically after a VM reboot (`restart: unless-stopped`).

## Troubleshooting

| Problem | Solution |
|---|---|
| Browser shows "connection refused" | Check that ports 80 and 443 are open in **VM → Networking**. |
| Caddy log: certificate error | `SITE_ADDRESS` must be exactly the DNS name, and port 80 must be reachable from the internet. |
| "Bad Request (400)" | The DNS name is missing in `DJANGO_ALLOWED_HOSTS`. Fix `.env`, then `docker compose up -d`. |
| "CSRF verification failed" when logging in | `DJANGO_CSRF_TRUSTED_ORIGINS` must be `https://<FQDN>`. |
| Validation fails with "RequestDisallowedByAzure" | The subscription only allows certain regions. Find them in Cloud Shell with `az policy assignment list --query "[].parameters" -o json` and pick one of them. |
| Size "not available" | Try `Standard_B2ats_v2` and `Standard_B1s` in each allowed region. |
| Build is killed (out of memory) | Make sure the swap file from step 5 is active: `free -h`. |
