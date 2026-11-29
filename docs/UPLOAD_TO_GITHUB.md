# Upload the supporting package

1. Extract BSPC_GitHub_Support_EN.zip and use the contents of GitHub_Upload as the repository root.
2. In SYN-aa/physiological-tool-selection, create an update branch from main for v1.2.0. Preserve the existing v1.1.0 release and tag for baseline citations.
3. If the older full publication package has already been uploaded, review the supplied removal list against the update branch. That list identifies publication files and superseded documentation outside this supporting package.
4. Upload root files and the two directory groups specified in the Chinese upload guide, committing each batch to the update branch. Browser uploads allow 100 files per batch and 25 MiB per file. Preserve directory structure.
5. Include .gitignore and .gitattributes. With Git uploads, .gitattributes preserves scientific input bytes. After a browser upload, verify the downloaded package against the manifest.
6. Open a pull request to main, inspect the file list and merge the update.
7. Create a release with tag v1.2.0 targeting the updated main commit. Use RELEASE_NOTES.md as the release description.
8. Download GitHub's generated source ZIP, extract it, and run python tools/verify_package.py from its root. Check that README links and the result CSVs open while logged out.
9. Use the accessible release URL in the journal data field and in docs/DATA_AVAILABILITY_GITHUB.md. The release includes only the supporting files listed by its manifest.

GitHub upload and release instructions are at https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository and https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository.
