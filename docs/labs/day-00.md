# Day 0 (optional) · Your own free cloud VM on Oracle Cloud

<div style="display:flex;align-items:center;gap:1.2rem;flex-wrap:wrap;padding:1rem 1.3rem;margin:0 0 1.2rem;border:1px solid #dcdcdc;border-radius:12px;background:#fff">
<img src="img/day-00/oracle-cloud-logo.png" alt="Oracle Cloud" style="height:34px;width:auto;border:0;margin:0;border-radius:0">
<span style="font-size:1.05rem;color:#5c5f5d">Always Free virtual machine · Ubuntu 24.04 · Apache Spark</span>
</div>

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 2–3 hours. For complete beginners. Facts checked against Oracle's documentation on 16 December 2026; free offers change, so read the linked pages again before you start.

## Goal
Create a free Linux virtual machine (VM) on Oracle Cloud that stays free, **without ever being charged**, and run a first Spark job on it. You will use it as a backup if Databricks Free Edition doesn't work for you, and to practise running your own server.

## Skills this proves
- **Cloud accounts and cost control:** budgets, alerts, free-tier limits.
- **Virtual machines:** shapes, images, SSH keys, public IP addresses.
- **Linux basics:** connecting with SSH, installing packages.
- **Spark:** running PySpark on your own server.

## Builds on what you know
| If you've… | Today |
|---|---|
| Rented or used any computer you reach over the internet | A **VM** is exactly that: a computer in a data centre that you control |
| Used a password to log in | **SSH keys** replace the password: a private key stays with you, a public key goes on the server |
| Never used the cloud | That's fine: every click is written out below |

**Which free VM is it?** Oracle is the only big provider whose always-free VM is large enough for Spark. Others are useful for other things:

| Provider | Free VM | Good for Spark? |
|---|---|---|
| **Oracle Cloud** | Arm VM, **1 OCPU + 6 GB RAM** in this lab (more is allowed free), for the life of the account | **Yes** |
| Google Cloud | one e2-micro, 1 GB RAM, always free in some US regions | No: too small |
| Azure | a small VM for 12 months with a new free account, plus trial credit | Small jobs only |
| AWS | new accounts get trial credits, not a permanent free VM | Small jobs only, while credits last |
| DigitalOcean | no free tier; trial credit, or student credit via the GitHub Student Pack | Yes, until the credit runs out |

## Before you start
- A **mobile phone** (for a text-message code) and a **credit or debit card in your own name**. Prepaid and virtual cards are often refused.
- 2–3 quiet hours. Sign-up can take a while to confirm.
- A computer with a terminal: **Terminal** on Mac, **PowerShell** on Windows. Both already include `ssh`.

## Steps

### 1. Understand the card before you type it (10 min)
Oracle asks almost everyone for a card. This is how it works, in Oracle's words: **"Your credit card will not be charged unless you upgrade your account."**

| | Free Tier account (what you create today) | After you click **Upgrade** to Pay As You Go |
|---|---|---|
| Card charged? | **No** | Yes, for anything above the free limits |
| Always Free VM | Free forever | Still free |
| Trial credit | US$300 for 30 days, for trying paid services | Not relevant |
| When the 30-day trial ends | Paid resources are removed; Always Free ones keep running | Paid resources keep running **and are billed** |

**The rule for this course: never click Upgrade.** As long as you don't upgrade, the worst that can happen is that something paid gets removed after 30 days, not that you get a bill.

**Expect a small charge of about $1.50 when you add your card.** This is Oracle checking that the card is real, not a bill. It shows up on your card as soon as you sign up, and it should be returned to you later (it was still pending when this sheet was written). It is normal, it doesn't mean you upgraded, and it doesn't mean you'll be charged again. If it hasn't gone after about a week, contact your bank or Oracle Support.

### 2. Sign up (30 min)
1. Open `https://www.oracle.com/cloud/free/` → **Start for free**.
2. Enter your country and email. Verify the email.
3. **Account name:** a short name you'll remember (it becomes part of your sign-in). Write it down.
4. **Home region: choose carefully.** Free VMs can only be created in your home region. Pick the region closest to you (for Australia, **Australia East (Sydney)** or **Australia Southeast (Melbourne)**).
5. Enter your address and mobile number, then the text-message code.
6. Add your card in the payment form. Read the screen: it says you won't be charged unless you upgrade.
7. Accept the agreement → **Start my free trial**. Wait for the "account is ready" email (minutes to a few hours).

When you click **Start my free trial**, this page appears:

![Oracle's "Thank you for signing up" page: the account may take up to 15 minutes to create](img/day-00/00-00-signup-thanks.jpg)

A few minutes later the "Get Started Now" email arrives. It holds your account name, user name, a reference number and your **Tenant ID** (blacked out here). Keep that email, and don't post those details anywhere.

![The "Get Started Now with Oracle Cloud" email, with the account details blacked out](img/day-00/00-01-account-ready.png)

The first time you sign in, Oracle asks you to **Enable Secure Verification**. This is multi-factor authentication (MFA): your password plus a second proof, such as a code from an authenticator app on your phone. Set it up. It protects an account that has your card on it.

![Oracle's "Enable Secure Verification" page, with the account name and email blacked out](img/day-00/00-02-secure-verification.png)

**Check it worked:** you can sign in at `https://cloud.oracle.com` with your account name, and you see the console home page. Your home region shows on the page, here **Australia Southeast (Melbourne)**:

![The Oracle Cloud console home page, showing the home region Australia Southeast (Melbourne)](img/day-00/00-03-home-region.jpg)

### 3. Put a fence around your money (20 min)
Do this **before** creating anything.

**3a. Make a budget with an email alert.**
1. Menu (☰) → **Billing & Cost Management** → **Budgets** → **Create Budget**. The menu button is at the top left of the console:

   ![The navigation menu button (☰) at the top left of the console](img/day-00/00-04-menu.jpg)

   ![The navigation menu open, with Billing & Cost Management highlighted](img/day-00/00-05-billing-menu.jpg)

2. Name: `zero-spend-alert`. Target: your root compartment. Amount: **US$1** per month.
3. Add an **alert rule**: type **Actual spend**, threshold **1%** of the budget, your email. Add a second rule: type **Forecast spend**, threshold **100%**.
   ![The Create Budget alert rule: Actual Spend, Percentage of Budget, threshold 1%, with the email blacked out](img/day-00/00-06-budget-alert-rule.png)
4. **Create**. The budget is listed as **Active**, Monthly, amount 1:

   ![The Budgets list showing zero-spend-alert as Active, Monthly, amount 1](img/day-00/00-07-budget-created.png)

**3b. Know where to check.**
- **Billing & Cost Management** → **Cost Analysis**: should show **$0.00**, or "There are no costs" on a new account. Usage appears here about 24 hours late.

  ![Cost analysis showing "There are no costs associated" for 1–16 December](img/day-00/00-08-cost-analysis.jpg)
- The banner at the top shows your trial days and credit left.

**3c. Put a reminder in your calendar for day 28 of your trial:** "Oracle trial ends. Check Cost Analysis is $0. Do NOT upgrade."

**Check it worked:** the budget is listed. A budget alert only *warns* you; the real protection is not upgrading (step 1).

### 4. Create an SSH key and the VM (40 min)
1. Menu → **Compute** → **Instances** → **Create instance**.
2. **Name:** `spark-vm`.
3. **Image and shape** → **Edit**:
   - Image → **Change image** → **Ubuntu** (Canonical) → **Canonical Ubuntu 24.04**.

     ![The Ubuntu tile by Canonical in the image list](img/day-00/00-08b-image-ubuntu.png)

     ![Canonical Ubuntu 24.04 selected: publisher Oracle, Free, Shielded instance](img/day-00/00-08c-image-ubuntu-2404.png)

     **Why Arm matters, even in the cloud:** a cloud VM still runs on a real processor, and processors come in families. **x86** (also called x86_64 or amd64) is Intel and AMD; **Arm** (also called **aarch64** or arm64) is Apple M-series Macs, phones, and Oracle's **Ampere A1**, the free shape. A program is built for one family, so Ubuntu has an x86 build and an Arm build. Once you pick the A1 shape, Oracle uses the Arm build for you. Later, if a download asks, choose **arm64 / aarch64**. Java, PySpark and Delta all work on Arm.
   - Shape → **Change shape** → **Ampere** → **VM.Standard.A1.Flex** → keep the default **1 OCPU** and **6 GB** memory. That is enough for this course's small Spark jobs. The Always Free allowance is larger, so you can raise it later (click **▸** next to the shape name to show the sliders) as long as the **Always Free-eligible** label stays.
   - Look for the **Always Free-eligible** label next to the shape and image. **No label, no click.**
4. **Networking.** These choices decide how your VM connects to the internet. A new account has no network yet, so choose:

   | Setting | Choose |
   |---|---|
   | VNIC name | leave empty: it is only a label for the VM's network card, and Oracle names it for you |
   | Primary network | **Create new virtual cloud network** |
   | Subnet | **Create new public subnet** |
   | Private IPv4 address | **Automatically assign private IPv4 address** |
   | Public IPv4 address | **Automatically assign public IPv4 address**: make sure it's ticked |
   | IPv6 | leave unticked |

   What the words mean:
   - **VCN (virtual cloud network):** your own private network inside Oracle's data centre, like the Wi-Fi network at home.
   - **Subnet:** a section of that network. A **public** subnet can reach the internet and be reached from it; a **private** subnet cannot.
   - **VNIC (virtual network interface card):** the VM's network card, which plugs it into the subnet.
   - **Private IP:** the VM's address inside the VCN, like `192.168.x.x` at home. Only your own cloud resources can use it.
   - **Public IP:** the VM's address on the internet. You need it to connect with SSH from your laptop in step 5.

   If you see **"You must select a public subnet to assign a public IPv4 address"**, and also **"You must select a subnet enabled to use IPv6"**, no subnet is chosen yet (the Subnet field says **Required**). A new account has nothing under "Select existing", so choose **Create new virtual cloud network** and **Create new public subnet**, and both warnings go away.

   **If "Automatically assign public IPv4 address" can't be ticked** (or the review says **Public IPv4 address: No**), build the network first with the VCN Wizard:
   1. In a new tab: Menu → **Networking** → **Virtual cloud networks** → **Start VCN Wizard** → **Create VCN with Internet Connectivity**.
   2. Name `spark-vcn`, compartment **(root)**. Type these ranges, and **check the VCN one**: the wizard may suggest `/24` for the VCN too, which fails.

      | Field | Type |
      |---|---|
      | VCN IPv4 CIDR block | `10.0.0.0/16` |
      | Public subnet IPv4 CIDR block | `10.0.0.0/24` |
      | Private subnet IPv4 CIDR block | `10.0.1.0/24` |

      Then **Next** → **Create**.
   3. Back in Create instance: **Select existing virtual cloud network** → `spark-vcn`, **Select existing subnet** → the **public** subnet. Now tick **Automatically assign public IPv4 address**.

   ![The VCN Wizard: a diagram of the VCN with a public and a private subnet, internet gateway, NAT gateway and service gateway; VCN name spark-vcn](img/day-00/00-11-vcn-wizard.png)

   The wizard creates a public subnet, an **internet gateway** (IG: the VCN's two-way door to the internet), a **NAT gateway** (lets the private subnet go *out* to the internet, nothing comes in), a **service gateway** (SG: reaches Oracle services such as Object Storage without the internet), route tables and a security list that allows SSH. You only use the public subnet today.

   ![The wizard's subnet settings: public subnet 10.0.0.0/24 and private subnet 10.0.1.0/24](img/day-00/00-12-vcn-subnets.png)

   **Why /16 for the VCN but /24 for the subnets?** The number after the slash says how many of the address's 32 bits are fixed; the rest are free. `10.0.0.0/16` fixes `10.0`, leaving 16 bits: 65,536 addresses (10.0.0.0 to 10.0.255.255). `10.0.0.0/24` fixes `10.0.0`, leaving 8 bits: 256 addresses (10.0.0.0 to 10.0.0.255). **Smaller number, bigger range.** The VCN is the suburb, each subnet a street in it: `10.0.0.x` is the public street, `10.0.1.x` the private one. Oracle keeps 3 addresses of each subnet for itself, so 253 are usable.

   **If you see "Specified CIDR block 10.0.1.0/24 is not contained in the VCN CIDR block 10.0.0.0/24":** the VCN range is too small to hold both subnets. Change the VCN's **IPv4 CIDR block** to `10.0.0.0/16` and keep the subnets as they are.

   **Check it worked:** the VCN shows **Available** with IPv4 CIDR block `10.0.0.0/16`. The **DNS Domain Name** (`sparkvcn.oraclevcn.com`) is the name ending used by the private DNS records from the instance form.

   ![spark-vcn Available, IPv4 CIDR block 10.0.0.0/16, with the compartment and OCID blacked out](img/day-00/00-13-vcn-available.png)

   Back in **Create instance**, the Primary VNIC section now looks like this. VNIC name empty, **spark-vcn**, and **public subnet-spark-vcn (regional)**. "Regional" means the subnet covers every availability domain in the region, so the VM can go in any of them.

   ![Primary VNIC: VNIC name empty, existing VCN spark-vcn, existing subnet public subnet-spark-vcn (regional), compartments blacked out](img/day-00/00-14-primary-vnic.png)

   Every option on this screen is explained in **Networking options explained** near the end of this sheet. A public IPv4 address on an Always Free VM costs nothing.

   If you see **"You must select a subnet enabled to use IPv6"**, untick **Assign IPv6 address from subnet prefix**. You don't need IPv6: the public IPv4 address is enough for SSH.

   **Advanced options:** keep the defaults. **Assign a private DNS record** gives the VM a name inside your network, the hostname can stay empty (Oracle uses the VM name), and **Let Oracle Cloud Infrastructure choose the best networking type** picks what fits the shape.
5. **Add SSH keys** → keep **Generate a key pair for me** → click **Download private key**. Oracle shows it only once: without it you can't get into the VM. **Download public key** is optional, as a backup.

   ![Add SSH keys: Generate a key pair for me, with the Download private key and Download public key buttons](img/day-00/00-10-ssh-keys.png)

   An **SSH key pair** is a lock and its only key:

   | File | What it is | Download? | Share? |
   |---|---|---|---|
   | Private key (`ssh-key-….key`) | The key you log in with. Oracle shows it only once | **Must** | **Never**: don't share, upload or screenshot its contents |
   | Public key (`ssh-key-….key.pub`) | The lock. Oracle copies it onto the VM for you anyway | **Recommended** | Safe: it only works with your private key |

   Why keep the public key too: you can put the same lock on another VM later (**Upload public key file (.pub)**), so one private key opens both; and it tells you which private key belongs to which VM.

   **Every time this page is opened again, it makes a new key pair.** If you reloaded the page, download the private key again: only the newest one opens this VM. Use the newest `ssh-key-…` files in step 5.
6. **Storage:** keep every default.

   | Option | Choose | Why |
   |---|---|---|
   | Specify a custom boot volume size | leave unticked (default about 47 GB) | Well under the 200 GB of free storage |
   | Use in-transit encryption | leave as it is | Free; encrypts data travelling between the VM and its disk |
   | Encrypt this volume with a key that you manage | leave unticked | Oracle already encrypts the disk with its own key; your own key needs a Vault |
   | Block volumes | none | Extra disks; each one uses up the free 200 GB |

   A **boot volume** is the VM's main disk: it holds Ubuntu and everything you install. It is detachable, so it can outlive the VM unless you delete it (see Clean up).
7. **Review** before you create. Check these lines:

   | Review line | Must say |
   |---|---|
   | Shape | VM.Standard.A1.Flex, 1 core OCPU, 6 GB memory (or VM.Standard.E2.1.Micro, 1 core OCPU, 1 GB memory) |
   | Image | Canonical Ubuntu 24.04 |
   | Networking | `spark-vcn` and **public subnet-spark-vcn** (or a new subnet with a CIDR block such as `10.0.0.0/24`) |
   | **Public IPv4 address** | **Yes**. If it says **No**, click **Edit** on Networking and tick **Automatically assign public IPv4 address**, or you can't connect in step 5 |
   | SSH keys | a line starting `ssh-rsa AAAA…`: your public key, safe to show. If it differs from an earlier attempt, the page made a new pair: use the private key downloaded this time |
   | Boot volume | default size, in-transit encryption Enabled |

   The Oracle Cloud Agent plugins (monitoring, Run Command and so on) and the Security section (Secure Boot and others, Disabled) can stay as they are.
8. **Create**. Wait until the status is **Running** (a few minutes) and copy the **Public IP address**.

   First the status shows **Provisioning**: the VM exists and Ubuntu is starting. The **Work requests** tab is Oracle's step-by-step log of long jobs; **Create instance: Succeeded, 100** means the VM is built. A minute or two later the status turns **Running**, and only then can you connect.

   ![spark-vm Provisioning, with the Create instance work request Succeeded at 100%](img/day-00/00-15-provisioning.png)

![The shape list: VM.Standard.A1.Flex, Always Free-eligible, 1 OCPU and 6 GB memory, with the Canonical Ubuntu 24.04 image](img/day-00/00-09-shape.png)

**If you see "Out of host capacity":** free Arm VMs are popular. Try another **availability domain** in step 3, or try again later the same day. Or use the smaller always-free **VM.Standard.E2.1.Micro** instead (Shape → **Specialty and previous generation** → VM.Standard.E2.1.Micro):

![VM.Standard.E2.1.Micro, Always Free-eligible, 1 OCPU and 1 GB memory](img/day-00/00-09b-shape-micro.png)

| | A1.Flex | E2.1.Micro |
|---|---|---|
| Cost | Free | Free |
| Processor | Arm (aarch64) | **x86 (amd64)**: Oracle picks the matching Ubuntu build |
| Memory | 6 GB | **1 GB**: Spark needs the swap file in step 6 |

Everything else in this sheet is the same.

### 5. Connect with SSH (20 min)
**Before you start: know where your private key is.** Every SSH command needs the key's full location (its **path**) after `-i`. If you don't know where the file is, SSH can't find it and you can't log in. So choose one place, move the key there, and write the path down.

| Where | Path on a Mac | Good for |
|---|---|---|
| Your **home folder** (the folder with your user name, such as `/Users/yourname`) | `~/oracle-spark.key` | Easiest to find |
| **Downloads** (where the browser saved it) | `~/Downloads/ssh-key-2026-12-16.key` | No moving needed, but easy to delete by accident when tidying up |
| The **hidden `.ssh` folder** in your home folder | `~/.ssh/oracle-spark.key` | The standard place for SSH keys; this sheet uses it |

`~` is short for your home folder: on a Mac, `~/Downloads` means `/Users/yourname/Downloads`. Wherever you put the key, use that same path in every `ssh -i …` command, and give the key a clear name such as `oracle-spark.key` so you know which server it opens.

To see where it is now, run `ls -t ~/Downloads/ssh-key-*` (newest first). In Finder, press **Cmd + Shift + .** to show hidden folders such as `.ssh`.

**Then find your VM's address.** In Oracle: **Compute** → **Instances** → **spark-vm** → **Details** tab. Check the status says **Running**, then under **Instance access** click **Copy** next to **Public IP address**. That number (four numbers with dots, such as `203.0.113.25`) is what you type in place of `YOUR_PUBLIC_IP` below.

![spark-vm Running, Details tab: General information and Instance access with the Public IP address; OCID, compartment and IP blacked out](img/day-00/00-16-instance-details.png)

Treat the public IP like a home address: anyone who has it can try to knock. Black it out in screenshots.

Mac (Terminal), using the `.ssh` folder:

```bash
# List your downloaded key files, newest first: use the newest pair
ls -t ~/Downloads/ssh-key-*

# Make the hidden .ssh folder if it isn't there yet, readable only by you
mkdir -p ~/.ssh && chmod 700 ~/.ssh

# Move the private key there with a clear name (change the first name to your file's)
mv ~/Downloads/ssh-key-2026-12-16.key ~/.ssh/oracle-spark.key

# Move the public key too, if you downloaded it
mv ~/Downloads/ssh-key-2026-12-16.key.pub ~/.ssh/oracle-spark.key.pub

# Lock the private key so only you can read it: SSH refuses keys others can read
chmod 600 ~/.ssh/oracle-spark.key

# Log in to the VM as the user "ubuntu" (put your VM's public IP in place of YOUR_PUBLIC_IP)
ssh -i ~/.ssh/oracle-spark.key ubuntu@YOUR_PUBLIC_IP
```

Windows (PowerShell):

```powershell
# Log in to the VM as "ubuntu", using the key in your Downloads folder (change XXXX to your file's name)
ssh -i $HOME\Downloads\ssh-key-XXXX.key ubuntu@YOUR_PUBLIC_IP
```

Type `yes` the first time. Your prompt changes to `ubuntu@spark-vm`: you are now inside your cloud computer.

![Terminal after logging in: Ubuntu welcome messages and the prompt ubuntu@spark-vm:~$](img/day-00/00-17-ssh-connected.png)

**Check it worked:** the prompt reads `ubuntu@spark-vm:~$`: user `ubuntu`, on the computer `spark-vm`, in its home folder `~`. The welcome messages:
- **Enable ESM Apps:** an offer of Ubuntu Pro (extra paid security updates). Ignore it.
- **The list of available updates is more than a week old:** step 6 starts with `sudo apt update`, which fixes it.
- **New release '26.04.1 LTS' available:** don't run `do-release-upgrade`. Stay on 24.04, which this sheet is tested on.
- **use "sudo <command>":** `ubuntu` is an ordinary user; `sudo` in front of a command runs it as administrator, for example to install software.

To leave the VM and go back to your Mac, type `exit`.

**If it fails:**
- `Permission denied (publickey)`: the wrong key file or the wrong user name. **The most common slip is leaving out `ubuntu@`**: `ssh -i oracle-spark.key 203.0.113.25` logs in as your *Mac's* user name, which doesn't exist on the VM. Always write `ubuntu@` before the IP.
- `Identity file oracle-spark.key not accessible`: SSH can't find the key from the folder you're in. A bare file name only works inside the folder that holds the key (here `~/.ssh`); from anywhere else use the full path, `~/.ssh/oracle-spark.key`.
- `UNPROTECTED PRIVATE KEY FILE` on Mac: you skipped `chmod 600`.
- `Connection timed out`: the VM is still starting, or it has no public IP. Check it says **Running** and shows a Public IP address.

### 6. Install Spark and run a first job (30 min)
**On the 1 GB E2.1.Micro only, first add a swap file.** Swap is disk space Linux uses as overflow memory when RAM is full: slower than RAM, but it stops Spark from crashing.

```bash
# Reserve a 2 GB file on the disk to use as swap
sudo fallocate -l 2G /swapfile

# Let only the administrator read it (it can hold copies of memory)
sudo chmod 600 /swapfile

# Format the file as swap space
sudo mkswap /swapfile

# Switch the swap on now
sudo swapon /swapfile

# Switch it on again automatically after every reboot
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Show memory and swap: the Swap line should say 2.0Gi
free -h
```

![free -h on the 1 GB VM: Mem total 952Mi, Swap total 2.0Gi](img/day-00/00-18-swap-on.png)

**Check it worked:** the **Swap** line shows **2.0Gi** total. On the **Mem** line, *total* is the VM's memory (about 1 GB); *available* is what new programs can still use. *buff/cache* is memory Linux borrows for speed and gives back when needed.

Then, on either shape, install Java and Spark (a few minutes):

```bash
# Refresh Ubuntu's list of available software
sudo apt update

# Install Java 17 (Spark runs on Java) and Python's tool for virtual environments
sudo apt install -y openjdk-17-jre-headless python3-venv

# Make a Python virtual environment called "spark": a private folder for this project's packages
python3 -m venv ~/spark

# Install Delta Lake for Spark; it brings PySpark with it
~/spark/bin/pip install delta-spark==4.5.0
```

Then run a first Spark job. You put the code in a file and run the file: this is easier than pasting Python straight into the terminal.

**a. Open a new, empty file in the `nano` text editor:**

```bash
# Open (or create) the file hello_spark.py in the nano editor
nano ~/hello_spark.py
```

**b. Paste this code into nano** (Copy button, then **Cmd + V** in the terminal):

```python
# hello_spark.py: a first Spark job, small enough for a 1 GB VM
print("1/4 Starting Spark... (30-60 seconds on a small VM, please wait)", flush=True)
from pyspark.sql import SparkSession

# Start Spark on this machine: all its cores, but only 512 MB of memory, and no web UI
spark = (SparkSession.builder.master("local[*]").appName("hello")
         .config("spark.driver.memory", "512m")
         .config("spark.ui.enabled", "false")
         .getOrCreate())
# Hide Spark's routine warnings from now on
spark.sparkContext.setLogLevel("ERROR")
print("2/4 Spark", spark.version, "started on", spark.sparkContext.defaultParallelism, "core(s)", flush=True)

# Make the numbers 0 to 999,999 and keep each one's last digit
df = spark.range(1_000_000).selectExpr("id % 10 AS digit")

# Count how many numbers end in each digit, and print the table
print("3/4 Counting 1,000,000 numbers by their last digit:", flush=True)
df.groupBy("digit").count().orderBy("digit").show()

# Shut Spark down cleanly
print("4/4 Done: Spark is working. Each digit should have 100000.", flush=True)
spark.stop()
```

**c. Save and leave nano:** press **Ctrl + O**, then **Enter** (saves), then **Ctrl + X** (exits). nano's shortcuts are listed at the bottom of its screen; `^` means Ctrl.

**d. Run it:**

```bash
# Run the file with the Python in your "spark" environment
~/spark/bin/python ~/hello_spark.py
```

It prints **1/4** straight away, then goes quiet while Spark starts. On the 1 GB Micro the whole run takes **about 3 minutes**; on A1 well under one. A few `WARN` lines before **2/4** are normal: Spark is only saying it picked the VM's network address and uses its built-in Java code.

**If you see a `>` prompt and nothing happens:** the terminal is waiting for you to finish a command (often a half-pasted one). Press **Ctrl + C** to get back to `ubuntu@spark-vm:~$` and try again.

![hello_spark.py output: Spark 4.3.0 started on 2 cores, a table of digits 0 to 9 each counting 100000, then 4/4 Done](img/day-00/00-19-spark-working.png)

**Check it worked:** ten rows, digits 0 to 9, each counting **100000**, then the line **4/4 Done: Spark is working**. The `WARNING: Using incubator modules` line is Java mentioning an optional speed feature, and `10.0.0.210` in the warnings is the VM's private address: both normal.

### 7. Keep it free while it sits there (10 min)
- **Oracle may reclaim an idle free VM.** In Oracle's words, a VM counts as idle when, over 7 days, CPU use (95th percentile), network use **and** memory use (on Arm) are all under 20%. Use it regularly, or expect to recreate it.
- **Stopping** the VM (Instance → **Stop**) is fine and costs nothing.
- Never create anything **without** the Always Free-eligible label.

## Networking options explained
Every option on the networking part of **Create instance**, in the order Oracle shows them. **Bold** in the last column is what this lab uses.

**Words you need first**
- **OCID (Oracle Cloud ID):** the unique ID of anything you create, such as `ocid1.vcn.oc1...`. Treat it like an account number: don't post it.
- **Compartment:** a folder for cloud resources, used to group them and to control who may use them. **(root)** is the top folder of your account, named after your account.
- **CIDR block:** a range of addresses written as start/size. `10.0.0.0/16` means 65,536 addresses from `10.0.0.0`; `10.0.0.0/24` means 256 addresses from `10.0.0.0`. The VCN gets a big range and each subnet a slice of it.
- **Security list:** the subnet's firewall. A new VCN gets a default one that lets in **SSH (port 22) from anywhere** and blocks every other incoming connection. That is why SSH works in step 5. A web page on the VM (such as the Spark UI on port 4040) needs a new rule, or an SSH tunnel.

**Primary VNIC**
| Option | What it means | Choose |
|---|---|---|
| VNIC name | A label for the VM's network card | **leave empty** |

**Primary network** (which VCN the VM joins)
| Option | What it means | Choose |
|---|---|---|
| Select existing virtual cloud network | Join a VCN you already made | once you have one |
| Create new virtual cloud network | Oracle makes a VCN for you, with an internet gateway, a route table and the default security list | **this, on a new account** |
| Specify OCID | Type the OCID of a VCN, for example one in another compartment | not needed |
| Virtual cloud network compartment | Which folder the VCN goes in | **(root)** |

**Subnet**
| Option | What it means | Choose |
|---|---|---|
| Select existing subnet | Use a subnet already in the VCN | once you have one |
| Create new public subnet | A subnet whose VMs may have public IP addresses and reach the internet | **this** |
| Subnet compartment | Which folder the subnet goes in | **(root)** |

A **private subnet** (not offered here) has no route from the internet. Companies put databases there, and reach them only through a VM in a public subnet or a VPN.

**Private IPv4 address** (the VM's address inside the VCN)
| Option | What it means | Choose |
|---|---|---|
| Automatically assign private IPv4 address | Oracle gives the next free address in the subnet, such as `10.0.0.123` | **this** |
| Manually assign private IPv4 address | You pick the address, for servers other machines must find at a fixed address | no |
| Provide existing private IPv4 OCID | Reuse an address you reserved earlier | no |

**Public IPv4 address** (the VM's address on the internet)
| Option | What it means | Choose |
|---|---|---|
| Automatically assign public IPv4 address | Oracle gives an **ephemeral** (temporary) public address. It stays when you stop and start the VM, and is gone when you terminate it | **tick it** |

The alternative is a **reserved** public IP, which you create separately and keep even after the VM is gone. Not needed here.

**IPv6 address assignment**
| Option | What it means | Choose |
|---|---|---|
| Assign IPv6 address from subnet prefix | Also give the VM a newer-style IPv6 address. Only works if the VCN and subnet were set up for IPv6 | **leave unticked** |

**Advanced options: DNS record** (DNS turns names into addresses)
| Option | What it means | Choose |
|---|---|---|
| Assign a private DNS record | Other machines in your VCN can reach the VM by name instead of by number | **this (default)** |
| Do not assign a private DNS record | Reach it by address only | no |
| Hostname | The VM's name in that record | **leave empty**: Oracle uses the VM name |
| Fully qualified domain name | The full name, built as hostname.subnet.vcn.oraclevcn.com. Works only inside your VCN, not on the internet | shown once a subnet is chosen |

**Advanced options: Launch options** (how the network card is built)
| Option | What it means | Choose |
|---|---|---|
| Let Oracle Cloud Infrastructure choose the best networking type | Oracle picks what suits the shape and image | **this** |
| Paravirtualized networking | A software network card. Fine for general work, and the VM can be moved live to other hardware during maintenance | no |
| Hardware-assisted (SR-IOV) networking | The VM talks to the real network card directly, which is faster with less delay. It can't be moved live, so maintenance means a reboot | no |

**Add SSH keys** (how you will log in)
| Option | What it means | Choose |
|---|---|---|
| Generate a key pair for me | Oracle makes the key pair; you download the private key once | **this** |
| Upload public key file (.pub) | Use a key pair you made yourself, for example with `ssh-keygen` | later, when you have your own |
| Paste public key | Same, by pasting the `.pub` text | later |
| No SSH keys | No way to log in with SSH | never for this lab |

## Clean up and cost
**Nothing to clean up yet:** leave the VM and network in place while you use them. They are free. When you're finished with the course, delete in this order (a network can't be deleted while a VM still uses it):

1. **The VM:** Compute → Instances → `spark-vm` → **Actions** (or **More actions**) → **Terminate**. Tick **Permanently delete the attached boot volume**, then confirm. Wait until the state is **Terminated**.
2. **The network:** Networking → Virtual cloud networks → `spark-vcn` → **Actions** → **Delete**. Oracle lists everything inside it (both subnets, the internet, NAT and service gateways, route tables, security lists) and deletes them together. If a VCN made by the instance form is also listed (named like `vcn-20261216-…`), delete it the same way.
3. **Keep** the budget `zero-spend-alert` and your account: both are free, and the alert keeps watching.

The VCN costs nothing even if you keep it; deleting it is tidiness, and it frees the name for next time. Deleting is permanent, so check the name before you confirm.

- Check **Cost Analysis** once a week: it should stay at **$0.00**.
- Cost: **$0**, as long as you don't upgrade and only use Always Free-eligible resources.

## What I learned
*(Write this yourself: 3–5 sentences. Prompts: What exactly protects you from a bill, and what only warns you? Why does the home region matter? What is the difference between your private and public SSH key?)*

Today I signed up for Oracle Cloud and built my first virtual machine (VM) on the Always Free tier. I named it `spark-vm` and chose a free shape, VM.Standard.E2.1.Micro. Then I set up its network: a virtual cloud network (VCN) with a public subnet and a public IP address, so I could reach the VM from my laptop. I kept the default storage. Oracle created an SSH key pair for me. I downloaded the private key and used it to connect to the VM as the `ubuntu` user. On the VM I installed Java and `delta-spark`, which is Delta Lake and brings PySpark with it. Then I ran my first Spark job, which counted a million numbers by their last digit.

## Check your understanding
**"How do you control cloud costs on a new project?"**
A good answer, from today's work: know the billing model before creating anything (free tier versus pay-as-you-go); set a budget with alerts on actual **and** forecast spend before the first resource; use only resources you have checked against the price list or free-tier label; tag and tidy up (terminate, delete volumes) when done; and remember an alert only warns you, so the account settings must stop the spend.

## Sources
- Oracle and Oracle Cloud are trademarks of Oracle and/or its affiliates. This lab is independent and is not affiliated with or endorsed by Oracle.
- Oracle, Always Free resources: `https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm`
- Oracle, Free Tier overview: `https://docs.oracle.com/iaas/Content/FreeTier/freetier.htm`
