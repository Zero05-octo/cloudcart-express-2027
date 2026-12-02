# Panduan Menulis Single-File Terraform `main.tf` — CloudCart Express

1. Buka file `terraform/main.tf` di editor Anda.
2. Isi setiap blok `# TODO` secara berurutan (Bagian 1 sampai Bagian 6).
3. Setiap selesai menulis satu bagian, jalankan `terraform validate` di folder `terraform/`:
   ```bash
   cd D:\LKS-Cloud-2027-GitHub-CICD-CloudCart\terraform
   terraform init
   terraform validate
   ```
4. Jika mengalami kendala sintaksis, Anda dapat mencocokkan kode Anda dengan kunci jawaban lengkap di `terraform/main.tf.solution`.
5. Setelah semua valid (`Success! The configuration is valid.`), jalankan:
   ```bash
   terraform apply -auto-approve
   terraform output live_web_url
   ```
