# Cutover runbook

Copy this file for each wave. Fill in every blank before the change is approved.

| | |
|---|---|
| Wave and applications | |
| Change number and window | |
| Who runs it, who decides | |
| Latest time to start a rollback | |
| How users will be told | |

## Go or no-go, one hour before

- [ ] The test move of every VM in this wave worked, and the owner signed it off
- [ ] Replication is up to date, with no errors
- [ ] A backup from today exists, and one restore has been tested
- [ ] DNS time to live was lowered at least a day ago
- [ ] Local administrator passwords work, in case domain sign-in fails
- [ ] BitLocker or LUKS recovery keys are at hand
- [ ] Monitoring alerts are paused for these VMs only

Any box empty means **no-go**.

## Move

| Step | Who | Planned | Actual |
|---|---|---|---|
| Stop the application, then the database | | | |
| Confirm no users are connected | | | |
| Start the final copy | | | |
| Source VMs are off, network cards disconnected | | | |
| Target VMs start | | | |
| Address, gateway, DNS and time are right | | | |
| Database first, then application, then web | | | |
| Owner tests the list below | | | |
| **Decide: keep or roll back** | | | |

## Owner's test list

- [ ] Sign in as a normal user
- [ ] Read a record, change it, read it again
- [ ] Run the longest report or job
- [ ] Check every connection to another system
- [ ] Compare speed with the figures recorded before the move

## Roll back

1. Stop the application on the target.
2. Decide what happens to data written since the move. Write the decision down.
3. Shut down the target VMs and disconnect their network cards.
4. Reconnect and start the source VMs, database first.
5. Repeat the owner's test list.

Never let both copies run on the network at once. They share a name, an address and a domain account.

## After

- [ ] First backup on the new platform finished, and one file restored
- [ ] Monitoring, patching and security agents report in
- [ ] Alerts back on
- [ ] Source VMs kept off until: ________
- [ ] Date to delete them, and who approves it: ________
