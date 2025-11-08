import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Fixture untuk menyiapkan database sebelum pengujian dan menghapus setelah selesai."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Fixture untuk koneksi database sementara."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Menguji apakah tabel 'users' berhasil dibuat."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    assert cursor.fetchone(), "Tabel 'users' harus ada dalam database."


def test_add_new_user(setup_database, connection):
    """Menguji penambahan pengguna baru ke database."""
    result = add_user('testuser', 'testuser@example.com', 'password123')
    assert result, "Fungsi add_user harus mengembalikan True jika berhasil menambah pengguna."

    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user is not None, "Pengguna harus tersimpan di database."


def test_add_existing_user(setup_database):
    """Menguji percobaan menambahkan pengguna dengan username yang sudah ada."""
    add_user('duplicate', 'dupe@example.com', '123')
    result = add_user('duplicate', 'other@example.com', '456')
    assert result is False, "Menambahkan pengguna dengan username sama harus gagal."


def test_authenticate_valid_user(setup_database):
    """Menguji autentikasi berhasil untuk pengguna yang valid."""
    add_user('validuser', 'valid@example.com', 'pass123')
    assert authenticate_user('validuser', 'pass123'), "Autentikasi harus berhasil untuk kredensial yang benar."


def test_authenticate_invalid_user(setup_database):
    """Menguji autentikasi gagal untuk pengguna yang tidak ada."""
    assert not authenticate_user('ghostuser', 'pass123'), "Autentikasi harus gagal jika pengguna tidak terdaftar."


def test_authenticate_wrong_password(setup_database):
    """Menguji autentikasi gagal jika kata sandi salah."""
    add_user('wrongpass', 'wrongpass@example.com', 'correctpass')
    assert not authenticate_user('wrongpass', 'wrongpass123'), "Autentikasi harus gagal jika kata sandi salah."


def test_display_users_output(setup_database, capsys):
    """Menguji tampilan daftar pengguna di output terminal."""
    add_user('display1', 'display1@example.com', 'abc')
    add_user('display2', 'display2@example.com', 'xyz')
    display_users()
    captured = capsys.readouterr()
    output = captured.out
    assert "Nama Pengguna: display1" in output
    assert "Nama Pengguna: display2" in output
    assert "Email:" in output
