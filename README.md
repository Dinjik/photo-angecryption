# Photo AngeCryption

Make a PNG photo that turns into a completely different photo when you encrypt it with a password. Decrypt it and the first photo comes back.

This uses ordinary AES-128 encryption. The trick is in how the file is built, so any standard AES tool gives the same result.

## How it works

Photo apps stop reading a PNG at its end marker (called IEND) and ignore anything after it. The script hides the second photo after that marker, scrambled in advance so that encrypting the file unscrambles it into a clean picture. It also picks the encryption's IV (a second code that goes with the password) so the encrypted file starts exactly like a real PNG.

The technique is by Ange Albertini and Jean-Philippe Aumasson. This script is a small Python 3 version of it.

## What you need

- Python 3 from [python.org](https://www.python.org/downloads/)
- The pycryptodome library
- Two photos saved as PNG (if yours are JPGs, open them in Paint and use Save as to pick PNG)

## Steps

Put `angecrypt.py` and your two photos in one folder, open a terminal there, then run these.

Install the library once.

```
pip install pycryptodome
```

Build the combined photo. The first photo is what it shows normally, the second is what appears after encryption.

```
python angecrypt.py build cat.png dog.png secret.png
```

It prints a key and an IV. Keep both.

Open `secret.png` and you'll see the cat. Now encrypt it, pasting in your key and IV.

```
python angecrypt.py encrypt secret.png encrypted.png YOUR_KEY YOUR_IV
```

Open `encrypted.png` and you'll see the dog. To get the cat back, decrypt it.

```
python angecrypt.py decrypt encrypted.png back.png YOUR_KEY YOUR_IV
```

On Windows, if `python` isn't recognised, try `py` instead.

## Prove the encryption is real

You don't have to trust this script for the encryption step. OpenSSL (it comes with Git for Windows, run it from Git Bash) gives exactly the same file.

```
openssl enc -aes-128-cbc -K YOUR_KEY -iv YOUR_IV -nopad -in secret.png -out encrypted.png
```

## Change the password

The default key is `DinjikSecretKey!`. To use your own, edit `DEFAULT_KEY` near the top of `angecrypt.py`. It has to be exactly 16 characters.

## How to spot a file like this

- It's bigger than it should be, by roughly the size of the hidden photo.
- Open it in a hex editor like [HxD](https://mh-nexus.de/en/hxd/) and search for `IEND`. In a normal PNG it sits at the very end with only 4 bytes after it. In one of these, there's a large block of random looking data after it.

## Credits and further reading

- Ange Albertini and Jean-Philippe Aumasson, [A Binary Magic Trick, Angecryption](https://mcfp.felk.cvut.cz/publicDatasets/pocorgtfo/contents/articles/03-11.pdf), PoC||GTFO 0x03
- Axelle Apvrille and Ange Albertini, [Hide Android Applications in Images](https://www.blackhat.com/docs/eu-14/materials/eu-14-Apvrille-Hide-Android-Applications-In-Images.pdf), Black Hat Europe 2014
- Ange Albertini's file format work at [github.com/corkami](https://github.com/corkami)
