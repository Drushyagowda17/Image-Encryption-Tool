# Image Encryption Tool

GitHub Repository: https://github.com/Drushyagowda17/Image-Encryption-Tool.git

Clone the project:

```bash
git clone https://github.com/Drushyagowda17/Image-Encryption-Tool.git
```

## Run the Project

```bash
python run.py
```

`run.py` automatically:

* Installs required packages
* Starts the Flask server
* Opens the web interface in your browser

---

## Project Structure

```bash
image-encryption-tool/
├── run.py
├── server.py
├── encryptor.py
└── frontend/
    ├── index.html
    ├── css/style.css
    └── js/app.js
```

---

## Encryption Methods

* XOR Cipher
* Math Shift
* Pixel Shuffle
* Channel Rotation

---

## API

`POST /api/process`

### Parameters

* `file` → Image file
* `key` → Integer key
* `method` → xor / shift / swap / channel
* `mode` → encrypt / decrypt

Returns the processed encrypted/decrypted image in JSON format.
