import os, shutil, zipfile, plistlib, struct, sys

IPA = "PUBG_Mobile.ipa"
DYLIB = "cheat.dylib"
OUT = "PUBG_VOID.ipa"
TMP = "tmp_work"

def main():
    if not os.path.exists(IPA):
        print(f"[-] {IPA} не найден!")
        return
    if not os.path.exists(DYLIB):
        print(f"[-] {DYLIB} не найден! Скачай с GitHub или собери.")
        return

    print("[1] Распаковка IPA...")
    if os.path.exists(TMP):
        shutil.rmtree(TMP)
    with zipfile.ZipFile(IPA) as z:
        z.extractall(TMP)

    # Ищем .app
    payload = os.path.join(TMP, "Payload")
    apps = [d for d in os.listdir(payload) if d.endswith('.app')]
    if not apps:
        print("[-] .app не найден!")
        return
    app = os.path.join(payload, apps[0])
    print(f"[2] Найден: {apps[0]}")

    # Копируем dylib
    shutil.copy2(DYLIB, os.path.join(app, "cheat.dylib"))
    print("[3] dylib скопирован")

    # Патчим Info.plist — добавляем DYLD_INSERT_LIBRARIES
    plist_path = os.path.join(app, "Info.plist")
    with open(plist_path, 'rb') as f:
        plist = plistlib.load(f)

    # Добавляем переменную окружения для загрузки dylib
    env = plist.get("LSEnvironment", {})
    env["DYLD_INSERT_LIBRARIES"] = "@executable_path/cheat.dylib"
    plist["LSEnvironment"] = env
    plist["CFBundleExecutable"] = "GamePlayer"

    with open(plist_path, 'wb') as f:
        plistlib.dump(plist, f)
    print("[4] Info.plist пропатчен")

    # Патчим Mach-O — добавляем LC_LOAD_DYLIB
    binary = os.path.join(app, "GamePlayer")
    if os.path.exists(binary):
        with open(binary, 'rb') as f:
            data = bytearray(f.read())

        # Добавляем команду загрузки dylib
        name = b"@executable_path/cheat.dylib\x00"
        cmd_size = (24 + len(name) + 7) & ~7
        cmd = bytearray(cmd_size)
        struct.pack_into('<I', cmd, 0, 0x0C)      # LC_LOAD_DYLIB
        struct.pack_into('<I', cmd, 4, cmd_size)   # size
        struct.pack_into('<I', cmd, 8, 24)          # offset
        struct.pack_into('<I', cmd, 12, 0x10000000) # timestamp
        struct.pack_into('<I', cmd, 16, 0x10000000) # version
        struct.pack_into('<I', cmd, 20, 0x10000000) # compat
        cmd[24:24+len(name)] = name

        # Вставляем после всех команд
        hdr_size = 32
        ncmds = struct.unpack_from('<I', data, 16)[0]
        cmds_size = struct.unpack_from('<I', data, 20)[0]
        insert_at = hdr_size + cmds_size
        data[insert_at:insert_at] = cmd

        # Обновляем заголовок
        struct.pack_into('<I', data, 16, ncmds + 1)
        struct.pack_into('<I', data, 20, cmds_size + cmd_size)

        with open(binary, 'wb') as f:
            f.write(data)
        print("[5] Mach-O пропатчен (+ LC_LOAD_DYLIB)")
    else:
        print("[-] GamePlayer не найден, но Info.plist сработает")

    # Упаковываем
    print("[6] Упаковка IPA...")
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(TMP):
            for f in files:
                z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), TMP))

    shutil.rmtree(TMP)
    print(f"\n[+] ✅ {OUT} — {os.path.getsize(OUT)/1024/1024:.1f} MB")

if __name__ == "__main__":
    main()
