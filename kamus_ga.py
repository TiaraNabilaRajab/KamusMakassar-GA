import random
import string

KAMUS = {
    "gaba": "Padi",
    "gakde": "Kedai",
    "ana": "Anak",
    "balla": "Rumah",
    "jene": "Air",
    "juku": "Ikan",
    "jangang": "Ayam",
    "tedong": "Kerbau",
    "jabe": "Manja",
    "bembe": "Kambing",
    "besok": "Tarik",
    "biseang": "Perahu",
    "lino": "Dunia",
    "langi": "Langit",
    "butta": "Tanah",
    "bosi": "Hujan",
    "allo": "Matahari",
    "ballorang": "Penakut",
    "gammara": "Gagah",
    "pepek": "Api",
    "anging": "Angin",
    "iek": "Iya",
    "ikau": "Kamu",
    "daung": "Daun",
    "buah": "Buah",
    "pare": "Padi",
    "beras": "Beras",
    "kaluku": "Kelapa",
    "ulu": "Kepala",
    "mata": "Mata",
    "lima": "Tangan",
    "bangkeng": "Kaki",
    "toli": "Telinga",
    "iling": "Hidung",
    "kakjala": "Mahal",
    "nganga": "Mulut",
    "laccuk": "Licin",
    "sandala": "Sandal",
    "songkok": "Kopiah",
    "sekola": "Sekolah",
    "kacci": "Kecut",
    "kadangkang": "Merangkak",
    "nai": "Siapa",
    "nakke": "Saya",
    "nakkuk": "Rindu",
    "jappa": "Jalan",
    "tinro": "Tidur",
    "mangnganre": "Makan",
    "pacce": "Pedih",
    "bambalak": "Nakal",
}
UKURAN_POPULASI = 10
PROB_CROSSOVER = 0.8
PROB_MUTASI = 0.1
MAX_GENERASI = 1000
GEN_ALPHABET = string.ascii_lowercase  

state = {
    "target": None,        # kata target (string)
    "populasi": [],        # list kromosom (string)
    "fitness": [],         # list nilai fitness
    "orang_tua": [],       # hasil seleksi roulette
    "anak": [],            # hasil crossover
    "hasil_mutasi": [],    # hasil mutasi
    "generasi": 0,
}

def buat_kromosom(panjang):
    """Membangkitkan satu kromosom (kata acak) dengan panjang tertentu."""
    return "".join(random.choice(GEN_ALPHABET) for _ in range(panjang))


def hitung_fitness(kromosom, target):
    """Fitness = jumlah karakter yang sama pada posisi yang sama dengan target."""
    return sum(1 for a, b in zip(kromosom, target) if a == b)


def buat_populasi_awal(target, tampil=True):
    """Membangkitkan populasi awal secara acak."""
    populasi = [buat_kromosom(len(target)) for _ in range(UKURAN_POPULASI)]
    state["populasi"] = populasi
    state["fitness"] = []
    state["orang_tua"] = []
    state["anak"] = []
    state["hasil_mutasi"] = []
    state["generasi"] = 0
    if tampil:
        print("\n--- POPULASI AWAL (GENERASI 0) ---")
        print(f"Target        : '{target}' (panjang {len(target)} karakter)")
        print(f"Ukuran populasi: {UKURAN_POPULASI} kromosom\n")
        for i, k in enumerate(populasi, 1):
            print(f"  Kromosom {i:2d} : {k}")
    return populasi


def evaluasi_fitness(tampil=True):
    """Menghitung fitness seluruh populasi dan menampilkan detail perhitungan."""
    target = state["target"]
    populasi = state["populasi"]
    fitness = []
    if tampil:
        print("\n--- PERHITUNGAN FITNESS ---")
        print(f"Target : '{target}'")
        print("Rumus  : fitness = jumlah huruf yang sama pada posisi yang sama\n")
    for i, krom in enumerate(populasi, 1):
        f = hitung_fitness(krom, target)
        fitness.append(f)
        if tampil:
            cocok = "".join("^" if a == b else "-" for a, b in zip(krom, target))
            posisi_cocok = [str(j + 1) for j, (a, b) in
                            enumerate(zip(krom, target)) if a == b]
            print(f"  Kromosom {i:2d} : {krom}")
            print(f"  Target      : {target}")
            print(f"  Kecocokan   : {cocok}")
            if posisi_cocok:
                print(f"  Posisi cocok: {', '.join(posisi_cocok)}")
            print(f"  Fitness     = {f} / {len(target)}\n")
    state["fitness"] = fitness
    if tampil:
        total = sum(fitness)
        print(f"  Total fitness populasi = {' + '.join(map(str, fitness))} = {total}")
        terbaik = max(range(len(fitness)), key=lambda i: fitness[i])
        print(f"  Kromosom terbaik       = Kromosom {terbaik + 1} "
              f"('{populasi[terbaik]}') dengan fitness {fitness[terbaik]}")
    return fitness


def seleksi_roulette(tampil=True):
    """Seleksi orang tua dengan metode Roulette Wheel."""
    populasi = state["populasi"]
    fitness = state["fitness"]
    total = sum(fitness)

    if tampil:
        print("\n--- SELEKSI ROULETTE WHEEL ---")
        print(f"Total fitness = {total}\n")

    if total == 0:
        prob = [1 / len(populasi)] * len(populasi)
        if tampil:
            print("  Semua fitness = 0, probabilitas dibuat sama rata "
                  f"(1/{len(populasi)} = {prob[0]:.4f})\n")
    else:
        prob = [f / total for f in fitness]

    kumulatif = []
    jumlah = 0.0
    for p in prob:
        jumlah += p
        kumulatif.append(jumlah)

    if tampil:
        print(f"  {'Kromosom':<12}{'Fitness':<9}{'Probabilitas':<15}{'Kumulatif':<10}")
        for i, (k, f, p, kum) in enumerate(
                zip(populasi, fitness, prob, kumulatif), 1):
            rumus = f"{f}/{total}" if total > 0 else "-"
            print(f"  {i:2d}. {k:<9}{f:<9}{rumus:>5} = {p:.4f}   {kum:.4f}")
        print("\n  Proses pemilihan (putar roda roulette):")

    orang_tua = []
    for i in range(len(populasi)):
        r = random.random()
        for j, kum in enumerate(kumulatif):
            if r <= kum:
                orang_tua.append(populasi[j])
                if tampil:
                    print(f"  Putaran {i + 1:2d}: r = {r:.4f} <= {kum:.4f} "
                          f"-> terpilih Kromosom {j + 1} ('{populasi[j]}')")
                break

    state["orang_tua"] = orang_tua
    if tampil:
        print("\n  Hasil seleksi (calon orang tua):")
        for i, k in enumerate(orang_tua, 1):
            print(f"  Orang tua {i:2d} : {k}")
    return orang_tua


def crossover(tampil=True):
    """Single point crossover berpasangan dengan probabilitas PROB_CROSSOVER."""
    orang_tua = state["orang_tua"]
    anak = []
    if tampil:
        print("\n--- CROSSOVER (PINDAH SILANG SATU TITIK) ---")
        print(f"Probabilitas crossover (Pc) = {PROB_CROSSOVER}\n")

    for i in range(0, len(orang_tua) - 1, 2):
        p1, p2 = orang_tua[i], orang_tua[i + 1]
        r = random.random()
        if r <= PROB_CROSSOVER and len(p1) > 1:
            titik = random.randint(1, len(p1) - 1)
            c1 = p1[:titik] + p2[titik:]
            c2 = p2[:titik] + p1[titik:]
            if tampil:
                print(f"  Pasangan {i // 2 + 1}: r = {r:.4f} <= {PROB_CROSSOVER} "
                      f"-> CROSSOVER terjadi, titik potong = posisi {titik}")
                print(f"    Induk 1 : {p1[:titik]} | {p1[titik:]}")
                print(f"    Induk 2 : {p2[:titik]} | {p2[titik:]}")
                print(f"    Anak 1  : {p1[:titik]} + {p2[titik:]} = {c1}")
                print(f"    Anak 2  : {p2[:titik]} + {p1[titik:]} = {c2}\n")
        else:
            c1, c2 = p1, p2
            if tampil:
                print(f"  Pasangan {i // 2 + 1}: r = {r:.4f} > {PROB_CROSSOVER} "
                      f"-> TIDAK crossover (anak = salinan induk)")
                print(f"    Anak 1  : {c1}")
                print(f"    Anak 2  : {c2}\n")
        anak.extend([c1, c2])
    if len(orang_tua) % 2 == 1:
        anak.append(orang_tua[-1])
        if tampil:
            print(f"  Orang tua terakhir (ganjil) langsung diturunkan: "
                  f"{orang_tua[-1]}\n")

    state["anak"] = anak
    if tampil:
        print("  Hasil crossover (offspring):")
        for i, k in enumerate(anak, 1):
            print(f"  Anak {i:2d} : {k}")
    return anak


def mutasi(tampil=True):
    """Mutasi: setiap gen berpeluang PROB_MUTASI diganti huruf acak."""
    anak = state["anak"]
    hasil = []
    if tampil:
        print("\n--- MUTASI ---")
        print(f"Probabilitas mutasi (Pm) = {PROB_MUTASI}")
        print("Setiap gen diundi; jika r <= Pm maka gen diganti huruf acak.\n")

    total_gen = 0
    total_mutasi = 0
    for i, krom in enumerate(anak, 1):
        gen = list(krom)
        log_mutasi = []
        for pos in range(len(gen)):
            total_gen += 1
            r = random.random()
            if r <= PROB_MUTASI:
                lama = gen[pos]
                baru = random.choice(GEN_ALPHABET)
                gen[pos] = baru
                total_mutasi += 1
                log_mutasi.append(
                    f"    posisi {pos + 1}: r = {r:.4f} <= {PROB_MUTASI} "
                    f"-> '{lama}' diganti '{baru}'")
        baru_krom = "".join(gen)
        hasil.append(baru_krom)
        if tampil:
            if log_mutasi:
                print(f"  Kromosom {i:2d} : {krom} -> {baru_krom}")
                for baris in log_mutasi:
                    print(baris)
            else:
                print(f"  Kromosom {i:2d} : {krom} (tidak ada gen bermutasi)")

    state["hasil_mutasi"] = hasil
    if tampil:
        print(f"\n  Total gen diperiksa : {total_gen}")
        print(f"  Total gen bermutasi : {total_mutasi}")
        print("\n  Hasil akhir mutasi:")
        for i, k in enumerate(hasil, 1):
            print(f"  Kromosom {i:2d} : {k}")
    return hasil


def generasi_baru(tampil=True):
    """Populasi baru = hasil mutasi + elitisme (kromosom terbaik dipertahankan)."""
    target = state["target"]
    populasi_lama = state["populasi"]
    fitness_lama = state["fitness"]
    hasil_mutasi = state["hasil_mutasi"]

    idx_terbaik = max(range(len(fitness_lama)), key=lambda i: fitness_lama[i])
    elit = populasi_lama[idx_terbaik]

    fitness_baru = [hitung_fitness(k, target) for k in hasil_mutasi]
    idx_terburuk = min(range(len(fitness_baru)), key=lambda i: fitness_baru[i])

    populasi_baru = list(hasil_mutasi)
    if hitung_fitness(elit, target) > fitness_baru[idx_terburuk]:
        diganti = populasi_baru[idx_terburuk]
        populasi_baru[idx_terburuk] = elit
    else:
        diganti = None

    state["populasi"] = populasi_baru
    state["generasi"] += 1
    state["fitness"] = [hitung_fitness(k, target) for k in populasi_baru]
    state["orang_tua"] = []
    state["anak"] = []
    state["hasil_mutasi"] = []

    if tampil:
        print(f"\n--- GENERASI BARU (GENERASI {state['generasi']}) ---")
        print(f"  Elitisme: kromosom terbaik generasi lama = '{elit}' "
              f"(fitness {hitung_fitness(elit, target)})")
        if diganti is not None:
            print(f"  Kromosom terburuk hasil mutasi '{diganti}' "
                  f"digantikan oleh elit '{elit}'\n")
        else:
            print("  Elit tidak lebih baik, populasi hasil mutasi dipakai penuh\n")
        print(f"  {'No':<4}{'Kromosom':<15}{'Fitness'}")
        for i, (k, f) in enumerate(zip(populasi_baru, state["fitness"]), 1):
            tanda = "  <-- TARGET DITEMUKAN!" if k == target else ""
            print(f"  {i:<4}{k:<15}{f}/{len(target)}{tanda}")
        terbaik = max(state["fitness"])
        print(f"\n  Fitness terbaik generasi {state['generasi']} = "
              f"{terbaik}/{len(target)}")
    return populasi_baru

def menu_tampilkan_kamus():
    print("\n" + "=" * 60)
    print(" KAMUS BAHASA MAKASSAR - INDONESIA (50 KATA)")
    print("=" * 60)
    print(f" {'No':<5}{'Bahasa Makassar':<20}{'Arti (Indonesia)'}")
    print("-" * 60)
    for i, (kata, arti) in enumerate(KAMUS.items(), 1):
        print(f" {i:<5}{kata:<20}{arti}")
    print("=" * 60)


def menu_cari_kata():
    print("\n--- PENCARIAN KATA DALAM KAMUS ---")
    kata = input("Masukkan kata (Makassar atau Indonesia): ").strip().lower()
    if not kata:
        print("Input kosong!")
        return
    hasil = []
    for makassar, arti in KAMUS.items():
        if kata in makassar.lower() or kata in arti.lower():
            hasil.append((makassar, arti))
    if hasil:
        print(f"\nDitemukan {len(hasil)} hasil:")
        for makassar, arti in hasil:
            print(f"  {makassar:<20} = {arti}")
    else:
        print(f"Kata '{kata}' tidak ditemukan dalam kamus.")


def input_target():
    """Meminta kata target dari user (dari kamus atau input bebas)."""
    print("\nPilih sumber kata target:")
    print("  1. Ketik sendiri kata target")
    print("  2. Pilih dari kamus (acak)")
    pilih = input("Pilihan (1/2): ").strip()
    if pilih == "2":
        target = random.choice(list(KAMUS.keys()))
        print(f"Kata target dari kamus: '{target}' (artinya: {KAMUS[target]})")
    else:
        target = input("Masukkan kata target: ").strip().lower()
        if not target or not target.isalpha():
            print("Target harus berupa huruf tanpa spasi!")
            return None
        if target in KAMUS:
            print(f"Kata '{target}' ada di kamus, artinya: {KAMUS[target]}")
        else:
            print(f"Perhatian: kata '{target}' tidak ada di kamus, "
                  "GA tetap dijalankan.")
    return target


def menu_jalankan_ga():
    print("\n" + "=" * 60)
    print(" MENJALANKAN ALGORITMA GENETIKA")
    print("=" * 60)
    target = input_target()
    if not target:
        return
    state["target"] = target

    print(f"\nParameter GA:")
    print(f"  Ukuran populasi        = {UKURAN_POPULASI}")
    print(f"  Probabilitas crossover = {PROB_CROSSOVER}")
    print(f"  Probabilitas mutasi    = {PROB_MUTASI}")
    print(f"  Maksimum generasi      = {MAX_GENERASI}")
    print(f"  Panjang kromosom       = {len(target)}")

    print("\n" + "#" * 60)
    print(" DETAIL LENGKAP GENERASI PERTAMA (UNTUK LAPORAN)")
    print("#" * 60)
    buat_populasi_awal(target, tampil=True)
    evaluasi_fitness(tampil=True)

    if state["target"] in state["populasi"]:
        gen_ditemukan = 0
        print(f"\n>>> TARGET '{target}' langsung ditemukan pada populasi awal!")
    else:
        seleksi_roulette(tampil=True)
        crossover(tampil=True)
        mutasi(tampil=True)
        generasi_baru(tampil=True)

        print("\n" + "#" * 60)
        print(" GENERASI SELANJUTNYA (RINGKASAN)")
        print("#" * 60)
        gen_ditemukan = None
        while state["generasi"] < MAX_GENERASI:
            if target in state["populasi"]:
                gen_ditemukan = state["generasi"]
                break
            evaluasi_fitness(tampil=False)
            seleksi_roulette(tampil=False)
            crossover(tampil=False)
            mutasi(tampil=False)
            generasi_baru(tampil=False)
            terbaik_idx = max(range(len(state["fitness"])),
                              key=lambda i: state["fitness"][i])
            terbaik = state["populasi"][terbaik_idx]
            f_terbaik = state["fitness"][terbaik_idx]
            if state["generasi"] % 10 == 0 or f_terbaik == len(target):
                print(f"  Generasi {state['generasi']:4d} | terbaik: "
                      f"'{terbaik}' | fitness: {f_terbaik}/{len(target)}")
        if target in state["populasi"] and gen_ditemukan is None:
            gen_ditemukan = state["generasi"]

    print("\n" + "=" * 60)
    if gen_ditemukan is not None:
        print(f" HASIL: Target '{target}' DITEMUKAN pada generasi "
              f"{gen_ditemukan}!")
        if target in KAMUS:
            print(f" Arti kata '{target}' = {KAMUS[target]}")
    else:
        terbaik_idx = max(range(len(state["fitness"])),
                          key=lambda i: state["fitness"][i])
        print(f" Target belum ditemukan sampai generasi {MAX_GENERASI}.")
        print(f" Kromosom terbaik: '{state['populasi'][terbaik_idx]}' "
              f"(fitness {state['fitness'][terbaik_idx]}/{len(target)})")
    print("=" * 60)


def pastikan_target():
    """Memastikan target sudah ada sebelum menu 4-9 dijalankan."""
    if state["target"] is None:
        print("\nBelum ada kata target. Tentukan target terlebih dahulu.")
        target = input_target()
        if not target:
            return False
        state["target"] = target
    return True


def menu_tampilkan_populasi():
    if not pastikan_target():
        return
    buat_populasi_awal(state["target"], tampil=True)


def menu_hasil_fitness():
    if not pastikan_target():
        return
    if not state["populasi"]:
        print("\nPopulasi belum dibuat, membangkitkan populasi awal dulu...")
        buat_populasi_awal(state["target"], tampil=True)
    evaluasi_fitness(tampil=True)


def menu_seleksi_roulette():
    if not pastikan_target():
        return
    if not state["populasi"]:
        print("\nPopulasi belum dibuat, membangkitkan populasi awal dulu...")
        buat_populasi_awal(state["target"], tampil=True)
    if not state["fitness"]:
        print("\nFitness belum dihitung, menghitung fitness dulu...")
        evaluasi_fitness(tampil=True)
    seleksi_roulette(tampil=True)


def menu_crossover():
    if not pastikan_target():
        return
    if not state["orang_tua"]:
        print("\nSeleksi belum dilakukan, menjalankan tahap sebelumnya dulu...")
        if not state["populasi"]:
            buat_populasi_awal(state["target"], tampil=True)
        if not state["fitness"]:
            evaluasi_fitness(tampil=True)
        seleksi_roulette(tampil=True)
    crossover(tampil=True)


def menu_mutasi():
    if not pastikan_target():
        return
    if not state["anak"]:
        print("\nCrossover belum dilakukan, menjalankan tahap sebelumnya dulu...")
        if not state["populasi"]:
            buat_populasi_awal(state["target"], tampil=True)
        if not state["fitness"]:
            evaluasi_fitness(tampil=True)
        if not state["orang_tua"]:
            seleksi_roulette(tampil=True)
        crossover(tampil=True)
    mutasi(tampil=True)


def menu_generasi_baru():
    if not pastikan_target():
        return
    if not state["hasil_mutasi"]:
        print("\nMutasi belum dilakukan, menjalankan tahap sebelumnya dulu...")
        if not state["populasi"]:
            buat_populasi_awal(state["target"], tampil=True)
        if not state["fitness"]:
            evaluasi_fitness(tampil=True)
        if not state["orang_tua"]:
            seleksi_roulette(tampil=True)
        if not state["anak"]:
            crossover(tampil=True)
        mutasi(tampil=True)
    generasi_baru(tampil=True)

def tampilkan_menu():
    print(" ALGORITMA GENETIKA - KAMUS BAHASA MAKASSAR")
    if state["target"]:
        print(f" Target saat ini : '{state['target']}' "
              f"| Generasi: {state['generasi']}")
    print("  1. Tampilkan Kamus")
    print("  2. Cari Kata")
    print("  3. Jalankan Algoritma Genetika (lengkap sampai ketemu)")
    print("  4. Tampilkan Populasi (populasi awal acak)")
    print("  5. Hasil Fitness")
    print("  6. Seleksi Roulette")
    print("  7. Cross Over")
    print("  8. Mutasi")
    print("  9. Generasi Baru")
    print(" 10. Keluar")


def main():
    print("Selamat datang di Program GA Kamus Bahasa Makassar!")
    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu (1-10): ").strip()
        if pilihan == "1":
            menu_tampilkan_kamus()
        elif pilihan == "2":
            menu_cari_kata()
        elif pilihan == "3":
            menu_jalankan_ga()
        elif pilihan == "4":
            menu_tampilkan_populasi()
        elif pilihan == "5":
            menu_hasil_fitness()
        elif pilihan == "6":
            menu_seleksi_roulette()
        elif pilihan == "7":
            menu_crossover()
        elif pilihan == "8":
            menu_mutasi()
        elif pilihan == "9":
            menu_generasi_baru()
        elif pilihan == "10":
            print("\nTerima kasih! Program selesai.")
            break
        else:
            print("Pilihan tidak valid, masukkan angka 1-10.")


if __name__ == "__main__":
    main()
