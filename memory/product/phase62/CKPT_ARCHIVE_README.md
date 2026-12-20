# Pipeline checkpoint archive (iteration 106, disk-low response)
Completed-batch draft / verify checkpoints (*.ckpt.json, untouched > 3 h, no running lane's chapter) were packed losslessly into
ckpt_archive_20261219.tar.gz on 19 Dec 2026 to free space on /app (97 % full). Restore one file:
    tar xzf ckpt_archive_20261219.tar.gz <name>.ckpt.json
Running chapters keep their live checkpoints; resume never needs a completed batch's checkpoint.
