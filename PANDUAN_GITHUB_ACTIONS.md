# Panduan Praktik Git & GitHub Actions CI/CD (LKS Cloud Computing 2027)
## Studi Kasus: CloudCart Express

Ikuti langkah-langkah ini untuk belajar menggunakan **Git**, melakukan **Push ke GitHub**, mengatur **GitHub Secrets**, dan melihat **GitHub Actions** men-deploy website Anda ke AWS secara otomatis!

---

### Langkah 1: Buat Repository Baru di GitHub
1. Buka [https://github.com](https://github.com) dan login ke akun GitHub Anda.
2. Klik tombol **+** di pojok kanan atas -> **New repository**.
3. Isi **Repository name**: `cloudcart-express-2027` (pilih *Private* atau *Public*).
4. **Jangan** centang *Add a README file* (biarkan kosong).
5. Klik **Create repository**.

---

### Langkah 2: Push Kode Proyek ke GitHub
Buka terminal (PowerShell / Git Bash) di folder `D:\LKS-Cloud-2027-GitHub-CICD-CloudCart`:

```bash
cd D:\LKS-Cloud-2027-GitHub-CICD-CloudCart

# 1. Inisialisasi Git
git init

# 2. Cek status file yang akan di-commit
git status

# 3. Tambahkan semua file (file sensitif sudah otomatis diabaikan oleh .gitignore)
git add .

# 4. Buat commit pertama
git commit -m "feat: initial CloudCart Express codebase and GitHub Actions workflow"

# 5. Pastikan nama branch utama adalah 'main'
git branch -M main

# 6. Hubungkan ke repository GitHub Anda (ganti <USERNAME> dengan username GitHub Anda)
git remote add origin https://github.com/<USERNAME>/cloudcart-express-2027.git

# 7. Push ke GitHub!
git push -u origin main
```

---

### Langkah 3: Pasang AWS Credentials di GitHub Secrets
Agar GitHub Actions bisa login ke Amazon ECR dan mengupdate ECS Fargate di AWS Academy Learner Lab:
1. Buka halaman repository Anda di GitHub -> klik tab **Settings**.
2. Di menu kiri, pilih **Secrets and variables** -> **Actions**.
3. Klik **New repository secret** dan tambahkan 3 secret berikut (ambil nilainya dari **AWS Details -> Show** di AWS Academy Learner Lab):
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`
   - `AWS_SESSION_TOKEN`

---

### Langkah 4: Jalankan & Pantau GitHub Actions
1. Buka tab **Actions** di repository GitHub Anda.
2. Anda akan melihat workflow **"CloudCart CI/CD to Amazon ECS Fargate"** berjalan otomatis setiap kali ada `git push` ke branch `main`.
3. Workflow ini memiliki 2 job:
   - `test-and-lint`: Menjalankan `flake8` dan `pytest` (harus lulus >80% coverage).
   - `build-and-deploy`: Mem-build Docker image, push ke **Amazon ECR**, dan menjalankan `aws ecs update-service --force-new-deployment`.

---

### Langkah 5: Latihan Branching & Pull Request (Task 10)
```bash
# 1. Buat branch baru untuk fitur v2.0.0
git checkout -b feature/ui-v2

# 2. Edit src/web_app/app.py atau Dockerfile -> ubah APP_VERSION menjadi "2.0.0"
# 3. Commit dan push branch baru
git add .
git commit -m "feat: upgrade CloudCart web portal to v2.0.0"
git push -u origin feature/ui-v2
```
4. Buka GitHub -> klik **Compare & pull request** -> **Create pull request**.
5. Tunggu hingga job `test-and-lint` berwarna hijau, lalu klik **Merge pull request**.
6. GitHub Actions akan otomatis men-deploy versi `2.0.0` ke website live AWS Anda!
