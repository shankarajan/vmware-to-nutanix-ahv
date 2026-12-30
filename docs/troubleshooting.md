# Troubleshooting

Eighteen faults you may meet on the way from ESXi to AHV, in the order you would meet them.

Look one up from the command line:

```bash
python -m preflight explain "Move cannot connect to vCenter or an ESXi host"
```

## Preparing

### Move cannot connect to vCenter or an ESXi host

`AHV-01`

- **Cause:** The Move appliance cannot reach vCenter on TCP 443, or the hosts on TCP 902. DNS is the other common reason.
- **Check:** From the Move appliance, resolve every host name, then test both ports.
- **Fix:** Open the ports from Move to vCenter and to **every** host, not only the first one.
- **Source:** General engineering practice

### Move says a permission is missing in vCenter

`AHV-02`

- **Cause:** The account lacks two permissions that are easy to miss: "Provisioning: Allow virtual machine download" and "Cryptographic Operations: Direct Access".
- **Check:** Look at the role on the vCenter object itself, and check that it applies to child objects.
- **Fix:** Add both permissions to the role used by Move.
- **Source:** [Nutanix Move 6.3.3](https://next.nutanix.com/product-updates/nutanix-move-6-3-3-45958)

### Move loses contact with part of the network

`AHV-03`

- **Cause:** Move uses 172.17.0.0/16 and 172.18.0.0/16 inside the appliance. Your own networks may use them too.
- **Check:** Compare those ranges with your vCenter, host and guest networks.
- **Fix:** Place Move where those ranges are not needed, or ask Nutanix support how to change them.
- **Source:** [Nutanix Move 6.3.3](https://next.nutanix.com/product-updates/nutanix-move-6-3-3-45958)

### Preparing a Windows VM fails

`AHV-04`

- **Cause:** Move cannot sign in to the guest. Remote management is off, a firewall blocks it, or User Account Control limits the account.
- **Check:** Test Windows Remote Management from another server with the same account.
- **Fix:** Fix the access, or choose manual preparation and run the script that Move shows.
- **Source:** General engineering practice

## Copying data

### Failed to query changed blocks for snapshot

`AHV-05`

- **Cause:** Changed block tracking is on for the VM but not for every disk, or its tracking data is damaged.
- **Check:** Open the source agent log on Move, and look at the tracking setting of each disk.
- **Fix:** Delete all snapshots, turn tracking off, take and delete one snapshot, then start the migration plan again.
- **Source:** Nutanix community, [changed block error](https://next.nutanix.com/move-application-migration-19/move-cutover-fails-40438) and [turning tracking off first](https://next.nutanix.com/ahv-virtualization-27/nutanix-move-veeam-45057)

### DirectPath migration fails with two datastores that share a name

`AHV-06`

- **Cause:** Two clusters in one datacenter have datastores with the same name but different contents.
- **Check:** List datastore names for each cluster in the datacenter.
- **Fix:** Give each datastore a unique name before you create the plan.
- **Source:** [Nutanix Move 6.3.3](https://next.nutanix.com/product-updates/nutanix-move-6-3-3-45958)

### The copy is slow or never catches up

`AHV-07`

- **Cause:** The link is too small for the daily change, too many VMs copy at once, or backup jobs use the same snapshots.
- **Check:** Run `python -m preflight transfer`, then compare it with the real rate in Move.
- **Fix:** Make waves smaller, move backups to another time, and use a faster path between the platforms.
- **Source:** General engineering practice

### Snapshots pile up on the source VM

`AHV-08`

- **Cause:** A backup product and Move both take snapshots, and one could not be removed.
- **Check:** Look for a consolidation warning in vCenter, and free space on the datastore.
- **Fix:** Pause backups for the wave, consolidate, then continue. Turn backups on again after cutover.
- **Source:** General engineering practice

## Cutover

### Cutover fails because the cluster has no room for the VM

`AHV-09`

- **Cause:** The target VM asks for more CPU or memory than the cluster can give. Changing the size afterwards may not help.
- **Check:** Compare the VM with free memory on one host, not on the whole cluster.
- **Fix:** Delete the target VM that Move already created, correct the size, then retry.
- **Source:** [Nutanix Move 6.3.3](https://next.nutanix.com/product-updates/nutanix-move-6-3-3-45958)

### Windows stops with a blue screen on first start

`AHV-10`

- **Cause:** The VirtIO storage driver was not installed before the move.
- **Check:** Start the VM with its system disk attached as SATA. If it starts, the driver is the cause.
- **Fix:** Install Nutanix VirtIO, add a small SCSI disk so Windows loads the driver, then attach the system disk as SCSI again.
- **Source:** General engineering practice

### Linux stops at a dracut or emergency prompt

`AHV-11`

- **Cause:** The start-up image has no VirtIO driver, or a file still names disks as /dev/sdX.
- **Check:** Run `lsinitrd` and search for virtio. Read /etc/fstab for device names.
- **Fix:** Attach the disk as SCSI so names stay /dev/sdX, or rebuild the image with VirtIO drivers and use UUIDs in fstab.
- **Source:** [Citrix CTX691281](https://support.citrix.com/external/article/CTX691281/elm-wont-boot-after-migrating-elm-from-v.html), the same fault on one appliance

### A CentOS VM with Secure Boot does not start

`AHV-12`

- **Cause:** Known issue in Move 6.3.3 for CentOS 8.4 and 8.5.
- **Check:** Open the VM console and read the firmware message.
- **Fix:** Turn off Secure Boot, or reset its keys in the boot manager.
- **Source:** [Nutanix Move 6.3.3](https://next.nutanix.com/product-updates/nutanix-move-6-3-3-45958)

### A UEFI VM waits a long time before it starts

`AHV-13`

- **Cause:** The firmware tries an empty DVD drive or an old boot entry first.
- **Check:** Read the console for a failed boot entry.
- **Fix:** Remove the unused DVD drive, or correct the boot order.
- **Source:** Nutanix community, [slow first start](https://next.nutanix.com/ahv-virtualization-27/post-esxi-to-ahv-migration-vm-online-delay-30-minutes-observed-42531)

## After the move

### The VM has no network, or Windows says the address is already in use

`AHV-14`

- **Cause:** The old VMware network card is still registered with the fixed address, or the network on AHV has the wrong VLAN.
- **Check:** Show hidden devices in Device Manager. Compare the VLAN number with the old port group.
- **Fix:** Remove the old card, set the address again, and correct the VLAN on the AHV network.
- **Source:** General engineering practice

### Data disks are offline in Windows

`AHV-15`

- **Cause:** Windows treats the disks as new shared storage because of its SAN policy.
- **Check:** Run `diskpart`, then `san`.
- **Fix:** Set the policy with `san policy=OnlineAll`, then bring the disks online.
- **Source:** General engineering practice

### Hosts lose network links when a switch port channel is used

`AHV-16`

- **Cause:** The switch expects LACP and the AHV bond is still active-backup, or the other way round.
- **Check:** Compare the bond mode of the virtual switch in Prism with the switch configuration.
- **Fix:** Use the same mode on both sides. Active-backup needs no switch change and is the simplest start.
- **Source:** General engineering practice

### Backups fail, or old restore points are missing

`AHV-17`

- **Cause:** The backup job still points to vCenter. VMware snapshots and storage copies do not follow the VM.
- **Check:** Look for the VM in the new AHV backup job. Restore one old backup to AHV as a test.
- **Fix:** Create the AHV job before cutover, and keep the old backup server until its retention ends.
- **Source:** Nutanix community, [end-to-end migration notes](https://next.nutanix.com/ahv-virtualization-27/end-to-end-migration-workflow-esxi-to-ahv-45993)

### An application is slower than before

`AHV-18`

- **Cause:** The VM is wider than one processor socket, uses one disk for everything, or its host is overcommitted.
- **Check:** Compare CPU ready time and disk latency in Prism with figures from before the move.
- **Fix:** Match vCPUs to one socket, split data and logs across disks, and correct overcommitment.
- **Source:** General engineering practice
