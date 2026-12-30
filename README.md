# vmware-to-nutanix-ahv

[![tests](https://github.com/shankarajan/vmware-to-nutanix-ahv/actions/workflows/tests.yml/badge.svg)](https://github.com/shankarajan/vmware-to-nutanix-ahv/actions/workflows/tests.yml)

Your VMware renewal is coming and you are thinking about Nutanix AHV. This guide takes you from that thought to an empty vCenter: hardware from each vendor, the full design, the build, the cutover, and 18 faults with their fixes.

A small tool comes with it. It checks your VMs, looks up errors and works back from your renewal date. It never connects to your environment.

**Jump to:** [Start](#start) · [Architecture](#architecture) · [Workflow](#workflow) · [Hardware](#hardware) · [Licence dates](#what-the-licence-dates-mean-for-you) · [Guides](#guides) · [Limits](#assumptions-and-limits)

## Start

Requires Python 3.11 or later and has no dependencies.

```bash
git clone https://github.com/shankarajan/vmware-to-nutanix-ahv.git
cd vmware-to-nutanix-ahv
python -m preflight check examples/inventory.csv
```

| Ask | Command |
|---|---|
| Which VMs will cause trouble? | `python -m preflight check examples/inventory.csv` |
| What does this error mean? | `python -m preflight explain "0x7B after cutover"` |
| Do we still have time? | `python -m preflight timeline 2027-10-11` |
| How long will the copy take? | `python -m preflight transfer --gb 40000 --mbps 10000 --daily-change-gb 800` |

Exit codes: 0 is clean, 1 means something needs action, 2 means the input could not be used.

## Architecture

![Source VMware platform, the Nutanix Move appliance, and the target AHV cluster with Prism Central, storage, network, backup and recovery](docs/architecture.svg)

Open and edit in draw.io: [architecture](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fvmware-to-nutanix-ahv%2Fmain%2Fdocs%2Farchitecture.drawio) · [workflow](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fvmware-to-nutanix-ahv%2Fmain%2Fdocs%2Fworkflow.drawio) · [hardware options](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fvmware-to-nutanix-ahv%2Fmain%2Fdocs%2Fhardware-options.drawio)

Move reads each VM from vCenter and ESXi, keeps a copy in sync on the new cluster, then switches over in a short window. The source VM stays untouched and switched off, which is your way back.

## Workflow

![Workflow from inventory, through hardware choice, build, pilot and waves, to closing VMware](docs/workflow.svg)

## Hardware

| Route | What you buy | Choose it when |
|---|---|---|
| Certified nodes | Nutanix NX, Dell, HPE, Lenovo, Cisco or Fujitsu servers with disks inside | Servers are due for replacement |
| External array | Compute nodes, with Dell PowerFlex, Dell PowerStore or Everpure FlashArray | You own a recent supported array |
| Reuse | Little, if every part is on the compatibility list | Servers are under three years old |
| Public cloud | Nutanix Cloud Clusters on AWS, Azure or Google Cloud | You are leaving the data center, or need temporary room |

See [hardware and vendors](docs/hardware.md) for each vendor, sizing steps and the questions to ask.

## What the licence dates mean for you

| Date | What happens |
|---|---|
| Your own renewal date | The date that matters most. Find it in the contract, not in a news article. |
| October 11, 2027 | General support ends for vSphere 8, and service ends for NSX 4 and VMware Cloud Foundation 5.2 |
| October 31, 2027 | Last day of sale for vSphere Standard 8 and Enterprise Plus 8 in the European Economic Area |

Rules to confirm in writing with your reseller before you compare costs:

- **Cores.** VMware is licensed per physical core, with at least 16 cores counted for each processor.
- **Minimum order.** A 72-core minimum was reported in March 2025. Later reports disagree on whether it still applies, so ask.
- **Late renewal.** A 20% charge for renewing late was reported at the same time. Ask about that too.
- **Small sites.** vSphere Express, launched on November 4, 2026, covers up to 128 cores for one customer. If that is your whole estate, staying may be cheaper than moving.

Sources: [licensing dates for 2027](https://acemq.com/blogs/vmware-licensing-2027/), [core counting](https://eurokommerz.at/blog/vmware-licensing-after-broadcom/), [vSphere Express](https://www.storagereview.com/news/broadcom-vcf-portfolio-update-vsphere-express-live-recovery). These are press and reseller pages. Your quote is the final word.

## Should you move at all?

| Stay on VMware, for now | Move to AHV |
|---|---|
| Everything fits vSphere Express | The renewal costs more than new hardware and training |
| Less than six months remain and no pilot is done | You have nine months or more |
| A key application is only supported on VMware | Your software vendors support AHV in writing |
| You depend heavily on NSX or VMware automation | You use mostly basic virtualization |

A short renewal that buys time for a calm project can cost less than a rushed move.

## Guides

| Guide | What is in it |
|---|---|
| [Hardware and vendors](docs/hardware.md) | Routes, vendors, reuse checks, sizing |
| [Implementation](docs/implementation.md) | Eight phases, feature map, commands, exit tests |
| [Troubleshooting](docs/troubleshooting.md) | 18 faults: cause, check and fix |
| [Cutover runbook](docs/cutover-runbook.md) | Template for each wave, with rollback |

Going to a public cloud instead? See [vmware-to-azure](https://github.com/shankarajan/vmware-to-azure) and [vmware-to-aws](https://github.com/shankarajan/vmware-to-aws). To plan waves from an inventory, use [vmware-migration-readiness](https://github.com/shankarajan/vmware-migration-readiness).

## Assumptions and limits

- Facts were checked on December 30, 2026, mostly from vendor pages. Versions change often, so check again before you order or schedule.
- The tool and its examples are tested. The build steps were **not** run on a live Nutanix cluster for this project. Try them in a lab first.
- Faults marked "General engineering practice" come from how these systems work, not from a vendor article.
- "No blocker found" is not proof that a VM will move. Only a test move is.
- Treat a real inventory as confidential. Names ending in `.private.csv` are ignored by Git here.

## Questions and contributions

Hit a fault that is not listed? Open an issue with the message, the versions and what fixed it. Leave out names and addresses. See the [contribution guide](https://github.com/shankarajan/.github/blob/main/CONTRIBUTING.md).

## License and trademarks

[MIT](LICENSE). Diagrams were made with draw.io. This is an independent project, not affiliated with or endorsed by any vendor named here. Product names and icons belong to their owners.
