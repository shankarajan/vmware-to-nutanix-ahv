# Implementation

Eight phases. Do not start one until the one before has met its exit test.

## 1. Discover

1. Export the inventory with the columns in [examples/inventory.csv](../examples/inventory.csv).
2. Run `python -m preflight check inventory.private.csv`.
3. List what talks to what. Use firewall logs, not memory.
4. List everything that depends on **vCenter itself**: backup, monitoring, automation, virtual desktops, recovery tools.
5. Record speed before the move: CPU ready, memory use, disk latency, and one timed job per application.

**Exit test:** every VM has an owner, an application and a target.

## 2. Map VMware features

| You use today | On Nutanix | Watch for |
|---|---|---|
| ESXi | AHV | Included with the platform |
| vCenter | Prism Element for one cluster, Prism Central for all | Roles and names do not copy across |
| vMotion | Live migration | |
| DRS | Acropolis Dynamic Scheduling | Recreate affinity rules by hand |
| vSphere HA | AHV high availability | Turn on guaranteed reservation if you need it |
| vSAN | AOS storage | Choose two or three copies of data |
| Distributed switch and port groups | Virtual switch and networks | Record every VLAN before you start |
| NSX distributed firewall | Flow Network Security | Policies need translating and testing |
| Site Recovery Manager | Nutanix Disaster Recovery | Rebuild and test each recovery plan |
| VMware Tools | Nutanix Guest Tools and VirtIO | Remove VMware Tools after the move |
| Aria Operations | Prism Central and Nutanix Cloud Manager | Reports need rebuilding |
| PowerCLI | Nutanix APIs, PowerShell modules, Ansible, Terraform | Rewrite scripts early. This often takes longest. |
| Templates and content library | Images and templates | Rebuild clean images, do not copy old ones |

**Exit test:** every feature in use has a replacement or a written decision to drop it.

## 3. Design

- **Network:** a management VLAN for hosts and Controller VMs, and guest VLANs. Start with active-backup links.
- **Addresses:** each node needs a host, a Controller VM and a remote management (IPMI) address, plus one cluster address.
- **Names and time:** at least two DNS and NTP servers that do **not** run only on this cluster.
- **Storage:** few containers, compression on, copies set to match the business need.
- **Access:** single sign-on, named administrators, one sealed emergency account.
- **Backup:** confirm that your product and version support AHV before you order hardware.

**Exit test:** the design has been reviewed by network, security, backup and application teams.

## 4. Build

1. Rack, cable, and set the management addresses.
2. Update firmware to the versions on the compatibility list.
3. Image the nodes with Nutanix Foundation and create the cluster.
4. Deploy Prism Central, then connect sign-in, alerts, logs and email.
5. Create the networks:

```bash
acli net.create app-vlan120 vlan=120
acli net.list
```

6. Run every health check, and fix what it reports:

```bash
ncc health_checks run_all
cluster status
```

7. Pull a network cable, a disk and then a node. Watch what happens **now**, not in production.

**Exit test:** health checks are clean and a node failure did not stop a test VM.

## 5. Connect Move

1. Deploy the Nutanix Move appliance. Version 6.3.3 is for **new deployments only**. You cannot upgrade to it or from it.
2. Create a vCenter role for Move with the permissions in the release notes.
3. Open the ports your Move guide lists. Expect 443 to vCenter, 902 to every ESXi host and 9440 to Prism.
4. Add vCenter as the source and Prism Central as the target.
5. Choose the copy method. VDDK is the usual one. **DirectPath**, new in 6.3.3, works without VDDK.

**Exit test:** Move lists your VMs and one empty test VM has moved.

## 6. Pilot

Move five to ten VMs that nobody will miss for an hour. Include one of each: old Windows, new Windows, each Linux family, a large disk, and a UEFI VM.

1. Prepare the guests, automatically or with the script Move shows.
2. Copy the data and keep it in sync.
3. Test on an isolated network.
4. Cut over.
5. **Roll one back on purpose** and time it.

**Exit test:** you know your real copy speed, downtime per VM and rollback time.

## 7. Move in waves

- Keep an application together. Move its database, application and web servers in one wave.
- Move domain controllers by building new ones, not by copying.
- Rebuild clusters with shared disks. Do not copy them.
- Leave the hardest application until the team has done ten waves, but not until the last month.
- Use the [cutover runbook](cutover-runbook.md) each time.

**If you reuse your servers**, free them in turn: move VMs off, empty enough hosts to build a first three-node cluster, move the first waves, then add each emptied host. You run with less spare capacity in this phase, so agree the risk first.

**Exit test:** no production VM is left on the source, apart from written exceptions.

## 8. Close down VMware

1. Keep source VMs off for an agreed time. Two to four weeks is common.
2. Check that nothing still signs in to vCenter.
3. Keep one supported way to restore old VMware backups until their retention ends.
4. Remove VMware Tools and old network cards from guests.
5. Wipe disks, update asset records, and cancel support in writing.
6. Get the licence end confirmed in writing.

**Exit test:** finance, security and operations have signed the closure.
