# คู่มือใช้งาน line-expense-bot ทีละขั้น

คู่มือนี้พาตั้งแต่สร้างบอทใน LINE จนพิมพ์จดรายจ่ายได้จริง ใช้เวลาประมาณ 15-20 นาที

สิ่งที่ต้องมี: บัญชี LINE, Python 3.10+ บน Windows, อินเทอร์เน็ต

## ขั้นที่ 1: ติดตั้งโปรเจกต์

เปิด Command Prompt ในโฟลเดอร์โปรเจกต์ แล้วรัน:

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

(ถ้าดับเบิลคลิก `run_bot.bat` สคริปต์จะสร้าง `.venv` และติดตั้งให้เองครั้งแรก แต่ต้องมีไฟล์ `.env` ก่อน)

## ขั้นที่ 2: สร้าง Messaging API channel ใน LINE Developers

1. เข้า <https://developers.line.biz/console/> แล้วล็อกอินด้วยบัญชี LINE
2. กด **Create a new provider** ตั้งชื่อ (เช่น ชื่อของคุณ) แล้วกด Create
3. ในหน้า provider กด **Create a Messaging API channel**
4. กรอกข้อมูล: ชื่อ channel, คำอธิบาย, หมวดหมู่ (Category / Subcategory เลือกอะไรก็ได้ที่ใกล้เคียง), ที่อยู่อีเมล
5. ติ๊กยอมรับเงื่อนไข แล้วกด Create

> ถ้า LINE ให้สร้าง Messaging API ผ่าน LINE Official Account Manager ก่อน ให้สร้างบัญชี LINE Official Account
> แล้วไปที่ Settings > Messaging API > Enable Messaging API จากนั้นเลือก provider เดิม

## ขั้นที่ 3: เอา Channel secret และ Channel access token มาใส่ .env

1. เปิด channel ที่สร้าง ไปแท็บ **Basic settings** เลื่อนหา **Channel secret** แล้วคัดลอก
2. ไปแท็บ **Messaging API** เลื่อนล่างสุดหา **Channel access token (long-lived)** กด **Issue** แล้วคัดลอก
3. เปิดไฟล์ `.env` ในโฟลเดอร์โปรเจกต์ ใส่ค่า:

```
LINE_CHANNEL_SECRET=ค่า secret ที่คัดลอก
LINE_CHANNEL_ACCESS_TOKEN=ค่า token ที่คัดลอก
```

**อย่าแชร์สองค่านี้ให้ใคร และอย่าเอา `.env` ขึ้น GitHub** ใครได้ค่านี้ไปจะควบคุมบอทของคุณได้

## ขั้นที่ 4: ปิดข้อความตอบกลับอัตโนมัติของ LINE

ที่แท็บ **Messaging API** กดลิงก์ **Edit** ข้าง "LINE Official Account features" (จะเปิดหน้า LINE Official Account Manager) แล้วตั้งค่า:

- **Auto-reply messages**: ปิด
- **Greeting messages**: ปิด (หรือเปิดไว้ก็ได้ ถ้าอยากให้มีข้อความต้อนรับ)
- **Webhooks**: เปิด

ถ้าไม่ปิด auto-reply ผู้ใช้จะได้ข้อความตอบกลับซ้ำซ้อนกับบอท

## ขั้นที่ 5: รันบอทบนเครื่อง

ดับเบิลคลิก `run_bot.bat` จะเห็นหน้าต่างขึ้นข้อความทำนอง `Running on http://127.0.0.1:5000` ปล่อยหน้าต่างนี้เปิดทิ้งไว้

ทดสอบว่าเซิร์ฟเวอร์ขึ้น: เปิดเบราว์เซอร์ไปที่ `http://localhost:5000/` ต้องเห็นคำว่า `ok`

## ขั้นที่ 6: ทำ URL สาธารณะด้วย ngrok

LINE ส่ง webhook มาได้เฉพาะ URL แบบ https ที่เข้าถึงจากอินเทอร์เน็ต ngrok จะทำ URL ให้ชี้มาที่เครื่องคุณ

1. สมัครบัญชีฟรีที่ <https://ngrok.com/> แล้วดาวน์โหลด ngrok สำหรับ Windows
   (หรือรัน `winget install ngrok.ngrok`)
2. ตั้ง authtoken ตามที่หน้า dashboard ของ ngrok บอก (ทำครั้งเดียว):
   ```bat
   ngrok config add-authtoken <TOKEN ของคุณ>
   ```
3. เปิด Command Prompt หน้าต่างใหม่ (ปล่อย `run_bot.bat` ไว้) แล้วรัน:
   ```bat
   ngrok http 5000
   ```
4. หา URL ในบรรทัด **Forwarding** เช่น `https://abcd-1234.ngrok-free.app` คัดลอกไว้

หมายเหตุ: ngrok ฟรีจะได้ URL ใหม่ทุกครั้งที่เปิดใหม่ ต้องกลับไปตั้ง webhook URL ใหม่ในขั้นถัดไปทุกครั้ง
และต้องเปิด ngrok กับ `run_bot.bat` ค้างไว้ตลอดตอนใช้บอท

## ขั้นที่ 7: ตั้ง Webhook URL

1. กลับไป LINE Developers Console เปิด channel ของคุณ แท็บ **Messaging API**
2. ที่ **Webhook URL** กด **Edit** ใส่ URL จาก ngrok ตามด้วย `/callback` เช่น
   ```
   https://abcd-1234.ngrok-free.app/callback
   ```
3. กด **Update** แล้วกด **Verify** ต้องขึ้น **Success**
4. เปิดสวิตช์ **Use webhook** ให้เป็น ON

ถ้า Verify ไม่ผ่าน ดู[แก้ปัญหา](#แก้ปัญหา)ด้านล่าง

## ขั้นที่ 8: เพิ่มบอทเป็นเพื่อน

1. ในแท็บ **Messaging API** มี **QR code** ของบอท เปิดแอป LINE บนมือถือ สแกน QR นี้ แล้วกดเพิ่มเพื่อน
2. เปิดแชทกับบอท ลองพิมพ์:
   - `ช่วยเหลือ` ดูวิธีใช้
   - `ข้าว 50` จดรายจ่าย
   - `+เงินเดือน 5000` จดรายรับ
   - `สรุป` ดูยอดวันนี้และเดือนนี้
   - `ลบล่าสุด` ลบรายการล่าสุด
3. ดูไฟล์ผลลัพธ์ที่ `data\expenses.xlsx` (ปิดไฟล์ใน Excel ก่อนพิมพ์บันทึกครั้งต่อไป)

คนอื่นเพิ่มบอทเป็นเพื่อนด้วย QR เดียวกันได้ ข้อมูลแต่ละคนแยกกันตาม LINE user id และ `สรุป` / `ลบล่าสุด` ทำงานกับข้อมูลของตัวเองเท่านั้น

## แก้ปัญหา

| อาการ | สาเหตุที่พบบ่อย | วิธีแก้ |
|---|---|---|
| Verify ไม่ผ่าน (ขึ้น error) | `run_bot.bat` หรือ ngrok ไม่ได้เปิด / URL ไม่มี `/callback` / Channel secret ผิด | เช็คว่าทั้งสองโปรแกรมรันอยู่ URL ลงท้าย `/callback` และ secret ใน `.env` ถูก (แก้ `.env` แล้วต้องรัน `run_bot.bat` ใหม่) |
| `run_bot.bat` ขึ้น "ไม่พบไฟล์ .env" | ยังไม่ได้คัดลอก `.env.example` | `copy .env.example .env` แล้วใส่ค่า |
| พิมพ์แล้วบอทไม่ตอบ | ยังไม่เปิด Use webhook / URL ngrok เปลี่ยนแล้ว / access token ผิด | ตั้ง webhook URL ใหม่ ตรวจ token ใน `.env` ดู log ในหน้าต่าง `run_bot.bat` |
| ได้ข้อความตอบซ้ำสองอัน | ยังไม่ปิด Auto-reply ของ LINE | ทำขั้นที่ 4 |
| บอทตอบว่า "บันทึกไม่สำเร็จ" | เปิด `expenses.xlsx` ค้างใน Excel | ปิดไฟล์แล้วพิมพ์ใหม่ |
| บอทตอบว่า "พิมพ์รูปแบบไม่ถูกต้อง" | ลืมเว้นวรรคหรือตัวเลขไม่อยู่ท้ายสุด | พิมพ์แบบ `ข้าว 50` |

## ช่องทางติดต่อ

github.com/hunhups-hub
