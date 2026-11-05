from login import login1
username = str(input("Masukkan username: "))
password = str(input("Masukkan password: "))

if login1(username, password):
    print("Login berhasil!")
else:
    print("Login gagal! Username atau password salah.")
