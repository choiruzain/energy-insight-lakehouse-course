#!/bin/bash
# cloud-init.sh: sets up the course VM by itself on its first boot.
# Paste this whole file into Oracle's Create Instance page:
#   Show advanced options -> Management -> Initialization script -> Paste cloud-init script
# It does Day 0 step 6 for you: swap file, Java 17, a Python environment with
# delta-spark (which brings PySpark), the course code, and hello_spark.py.
# It runs as root, once. Progress goes to /var/log/course-setup.log.
# When it has finished, /home/ubuntu/SETUP_DONE exists.

exec > /var/log/course-setup.log 2>&1
set -x
U=ubuntu
H=/home/$U

# 1. Swap: only on a small VM (under 2 GB of memory), and only once
if [ "$(free -m | awk '/^Mem:/{print $2}')" -lt 2000 ] && [ ! -f /swapfile ]; then
  fallocate -l 2G /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

# 2. Java 17 (Spark runs on Java), Python's virtual environments, and Git
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y openjdk-17-jre-headless python3-venv git

# 3. The "spark" Python environment with Delta Lake and PySpark, owned by ubuntu
sudo -u $U python3 -m venv $H/spark
sudo -u $U $H/spark/bin/pip install --quiet delta-spark==4.5.0

# 4. The course code (needs the public course repo on GitHub)
sudo -u $U git clone https://github.com/choiruzain/energy-insight-lakehouse-course.git \
  $H/energy-insight-lakehouse-course || echo "Clone failed: is the course repo pushed?"

# 5. The first Spark job from Day 0, ready to run
cat > $H/hello_spark.py <<'PY'
# hello_spark.py: a first Spark job, small enough for a 1 GB VM
print("1/4 Starting Spark... (30-60 seconds on a small VM, please wait)", flush=True)
from pyspark.sql import SparkSession

spark = (SparkSession.builder.master("local[*]").appName("hello")
         .config("spark.driver.memory", "512m")
         .config("spark.ui.enabled", "false")
         .getOrCreate())
spark.sparkContext.setLogLevel("ERROR")
print("2/4 Spark", spark.version, "started on",
      spark.sparkContext.defaultParallelism, "core(s)", flush=True)

df = spark.range(1_000_000).selectExpr("id % 10 AS digit")
print("3/4 Counting 1,000,000 numbers by their last digit:", flush=True)
df.groupBy("digit").count().orderBy("digit").show()

print("4/4 Done: Spark is working. Each digit should have 100000.", flush=True)
spark.stop()
PY
chown $U:$U $H/hello_spark.py

# 6. Mark the end, with what got installed
{
  date
  java -version 2>&1 | head -1
  $H/spark/bin/pip show pyspark delta-spark | grep -E '^(Name|Version)'
  free -h | grep -i swap
} > $H/SETUP_DONE
chown $U:$U $H/SETUP_DONE
