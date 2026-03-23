# Fix network on every reboot
sudo ip link set ens33 up
sudo dhclient ens33

# Expand disk partition (run once after resizing in VirtualBox)
sudo apt-get install cloud-guest-utils -y
sudo growpart /dev/sda 3
sudo resize2fs /dev/sda3

# Free up space
sudo rm -rf /var/lib/snapd/cache/*
sudo rm -rf /var/lib/snapd/seed/*
sudo rm -rf /var/lib/snapd/snaps/*
sudo apt-get remove --purge snapd -y
sudo rm -rf /snap
sudo rm -rf /var/lib/snapd
sudo apt-get clean
