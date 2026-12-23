# Manual Google Drive archive backup and isolated restore

For the two existing encrypted V2 archives, Google Drive is the primary offsite
target. This path does not need AWS configuration. Legacy S3 paths and the
held stream-health workflow are unchanged. This command is not for playlists,
authorized-vault contents, channel discovery, or scheduled health history.

Install `v2/requirements-drive-archive.txt` in the owner environment. Supply a
short-lived Drive OAuth access token through `V2_ARCHIVE_DRIVE_ACCESS_TOKEN`
and the archive passphrase through the existing `V2_ARCHIVE_PASSPHRASE`.
Use the existing reviewed backup folder owned by the authenticated account in `V2_ARCHIVE_DRIVE_FOLDER_ID`; a
shared drive or a public, domain, group, or unreviewed user grant is rejected.
If the verified folder has named collaborators permitted to see this encrypted
backup, provide their reviewed email addresses in
`V2_ARCHIVE_DRIVE_APPROVED_USERS` (comma-separated). No permissions are changed.

Supply the independently recorded digest as `DELETED_BROKEN_ARCHIVE_SHA256`
or `DEDUP_ARCHIVE_SHA256` as appropriate. Do not derive a recovery digest from
an untrusted copy. For each archive:

```sh
PYTHONPATH=v2:. python -m v2.owner_drive_archive backup --archive DELETED_BROKEN_ARCHIVE \
  --file /private/source/DELETED_BROKEN_ARCHIVE.enc --receipt /private/receipts/broken.json
PYTHONPATH=v2:. python -m v2.owner_drive_archive restore --archive DELETED_BROKEN_ARCHIVE \
  --file /private/isolated/DELETED_BROKEN_ARCHIVE.enc --receipt /private/receipts/broken.json
```

For independent acceptance, execute restore in a separate authorized session
with a fresh Drive read credential, the trusted receipt, and a new private
output path. Backup verifies the retained revision and rechecks the uploaded file's
ownership, parent, current revision, size, digest and full permission list
before creating a private receipt atomically in an existing directory. If upload succeeds but
verification or receipt creation fails, check the private folder for an
unconfirmed copy before retrying. Restore validates that
revision, encrypted SHA-256, and authenticated decrypted content before
writing. Preserve the receipt and digest privately. Never put secrets, source
archives, or receipts in Git. A passing offline test or backup alone is not a
live restore receipt. No production archive or playlist is automatically replaced.


## Recover the existing pair as one isolated transaction

Do not create another backup to test recovery. Assemble the two previously
retained receipt objects into a private JSON mapping keyed exactly by the two
archive names. Both independently recorded ciphertext SHA-256 pins must be
available in the corresponding environment variables. In a separate
authorized owner session:

```sh
PYTHONPATH=v2:. python -m v2.owner_drive_archive restore-pair \
  --file /private/isolated/new-archive-pair --receipt /private/receipts/pair.json
```

Both receipt bindings are checked before the Drive connection; both retained
revisions are authenticated before creating the isolated result directory.
Any failed download, malformed receipt, digest mismatch, interruption or
existing output blocks recovery rather than exposing a partial pair. The
existing Drive files are read only. The recovered pair is not installed into
production. The separate Turkish authorized vault recovery preserves exact
authenticated ciphertext, original decisions, and private output permissions.
Actual keyed restore and device acceptance are separate from offline tests.
