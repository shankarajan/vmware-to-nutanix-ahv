# Hardware and vendors

You have three ways to get there. Which one fits depends on what you own and when it was bought.

![Three hardware routes: certified nodes with built-in disks, compute nodes with an external array, and cloud](hardware-options.svg)

## Route 1: certified nodes with built-in disks

Each server holds compute and storage. This is the original Nutanix design and has the fewest parts.

| Vendor | Product line to ask for | Good fit when |
|---|---|---|
| Nutanix | NX series | You want one company for hardware and software support |
| Dell | XC family, or listed PowerEdge servers | Dell is your server standard |
| HPE | ProLiant DX, or listed ProLiant servers | You use HPE iLO and OneView |
| Lenovo | ThinkAgile HX | You use Lenovo XClarity |
| Cisco | UCS with Nutanix | You keep Fabric Interconnects and Intersight |
| Fujitsu | PRIMEFLEX for Nutanix | Fujitsu is your support partner |
| Klas, KTNF, Curtiss-Wright PacStar | Listed models | Rugged, field or regional needs |

## Route 2: compute nodes with an external array

AHV hosts use a storage array you may already own.

| Array | State on December 30, 2026 | Notes |
|---|---|---|
| Dell PowerFlex | Supported | The first external storage supported |
| Everpure FlashArray (formerly Pure Storage) | Supported: //X, //XL and //C | Connects with NVMe over TCP |
| Dell PowerStore | Supported with Nutanix Cloud Infrastructure 7.6 | Connects with NVMe over TCP |
| NetApp AFF A-Series and some FAS | Announced for later in 2026 | I could not confirm a release date. Ask before you plan on it. |
| Any other array | Do not assume | Fibre Channel arrays used with VMware do not simply carry over |

Move can migrate some VMs on supported external storage **without copying the data**. Ask whether your array and versions qualify, because it can shorten the project by weeks.

## Route 3: Nutanix on a public cloud

Nutanix Cloud Clusters (NC2) runs AHV on bare metal in AWS, Azure and Google Cloud. Use it for a data center exit, for recovery, or as temporary room while you rebuild your own servers.

## Can you keep your servers?

Often, but check each model. Nutanix supports reuse of **some** vSAN ReadyNodes. A server that ran VMware well may still be missing from the list because of its disk controller, network card or firmware.

- [ ] Exact server model is on the vendor's Nutanix compatibility list
- [ ] Every disk, controller and network card is listed **for that model**
- [ ] Processor generation is supported by the AOS and AHV versions you will install
- [ ] BIOS and firmware versions match the list
- [ ] Boot device is a type and size on the list
- [ ] Vendor support contract stays valid with another hypervisor
- [ ] Support runs at least as long as the new licence

One unlisted part makes the node unsupported. If more than one check fails, price new nodes.

## Size it

Work these out from a month of real use, not from what each VM was given.

1. **Compute.** Add up peak CPU and memory. Add growth, then add one whole host so the cluster survives a failure.
2. **Controller VMs.** Each host runs a Nutanix Controller VM. Take its CPU and memory off what you can sell to applications.
3. **Storage.** Two copies of data means usable space is a little under half of raw. Three copies needs more nodes. Leave room to rebuild after a failed node.
4. **Network.** Two 25 Gb links per host is a sensible start. Storage traffic between nodes uses the same network.
5. **Nodes.** Plan for three or more in a main site. One and two-node clusters exist for small remote sites, with limits.

Use the Nutanix Sizer with your partner for the final design.

## Questions for every vendor

- Which support team do I call first for a fault between hardware and hypervisor?
- Who supplies firmware updates, and does Nutanix Life Cycle Manager install them?
- What is the delivery time, in writing?
- Is the licence tied to this hardware, or can I move it?
- What happens to price at the second renewal?

## Sources

- [Nutanix supported platforms and compatibility lists](https://www.nutanix.com/products/hardware-platforms)
- [Reusing vSAN ReadyNodes](https://www.nutanix.com/blog/nutanix-expands-support-for-vsan-ready-nodes)
- [PowerStore support and NVMe over TCP](https://virtualizationreview.com/articles/2026/07/28/nutanix-nci-7-6-adds-dell-powerstore-support.aspx)
- [FlashArray and NetApp plans](https://www.techtarget.com/it-infrastructure/news/366641595/Nutanix-expands-flexibility-by-building-out-external-storage)
