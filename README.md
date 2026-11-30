# line-expense-bot

LINE bot สำหรับจดรายรับรายจ่าย พิมพ์ข้อความสั้น ๆ ในแชท บอทบันทึกลงไฟล์ Excel ให้อัตโนมัติ
หลายคนใช้บอทตัวเดียวกันได้ ข้อมูลของแต่ละคนแยกกันตาม LINE user id

![ตัวอย่างการใช้งานจริงใน LINE](docs/bot-chat.jpg)

## บอททำอะไรได้บ้าง

| พิมพ์ | ผลลัพธ์ |
|---|---|
| `ข้าว 50` | บันทึกรายจ่าย 50 บาท หมวด "ข้าว" |
| `+เงินเดือน 5000` | บันทึกรายรับ 5,000 บาท หมวด "เงินเดือน" |
| `สรุป` | ยอดรับ / จ่าย / คงเหลือ ของวันนี้และเดือนนี้ |
| `รายการ` | 10 รายการล่าสุดพร้อมเลขลำดับ (1 = ล่าสุด) |
| `ลบ 3` | ลบรายการลำดับที่ 3 จากคำสั่ง `รายการ` |
| `ลบล่าสุด` | ลบรายการล่าสุดของคุณ |
| `ช่วยเหลือ` | แสดงวิธีใช้ |
| ข้อความอื่นที่รูปแบบผิด | บอทตอบวิธีพิมพ์ที่ถูกต้อง |

รายละเอียดการพิมพ์:
- หมวดมีเว้นวรรคได้ เช่น `กาแฟ ร้านหน้าปากซอย 60` (ตัวเลขต้องอยู่ท้ายสุด)
- จำนวนเงินใส่ทศนิยมสูงสุด 2 ตำแหน่งและใส่คอมมาได้ เช่น `ทีวี 12,500.50`
- จำนวนเงินต้องมากกว่า 0

ข้อมูลเก็บที่ `data/expenses.xlsx` คอลัมน์: วันที่, เวลา, user_id, ประเภท, หมวด, จำนวนเงิน
(เวลาใช้เขตเวลาไทย UTC+7)

## โครงสร้างโปรเจกต์

```
expense_bot/
  parser.py    แปลงข้อความเป็นคำสั่ง
  storage.py   อ่าน/เขียน Excel (openpyxl)
  service.py   logic หลัก: ข้อความเข้า -> ข้อความตอบ
  app.py       Flask + line-bot-sdk v3 (รับ webhook, ตรวจ signature)
tests/         pytest
docs/USER_GUIDE.md   คู่มือตั้งค่า LINE ทีละขั้น
run_bot.bat    ดับเบิลคลิกเพื่อรันเซิร์ฟเวอร์
start_tunnel.bat  ดับเบิลคลิกเพื่อเปิด URL สาธารณะ (Cloudflare Tunnel)
```

logic (parser / storage / service) ไม่ผูกกับ LINE จึงเทสต์ได้โดยไม่ต้องต่อ LINE

## ติดตั้ง (Windows)

ต้องมี Python 3.10 ขึ้นไป

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

แล้วเปิด `.env` ใส่ `LINE_CHANNEL_SECRET` และ `LINE_CHANNEL_ACCESS_TOKEN`
(วิธีเอาค่าทั้งสองดู [docs/USER_GUIDE.md](docs/USER_GUIDE.md))

## รันบอท

ดับเบิลคลิก `run_bot.bat` หรือรันเอง:

```bat
.venv\Scripts\python -m expense_bot.app
```

เซิร์ฟเวอร์ฟังที่พอร์ต 5000 (เปลี่ยนได้ด้วย `PORT` ใน `.env`) endpoint ของ webhook คือ `/callback`
ต้องทำ URL สาธารณะก่อน LINE จึงจะส่งข้อความเข้ามาได้ วิธีง่ายสุดคือดับเบิลคลิก `start_tunnel.bat`
(ติดตั้ง cloudflared ให้อัตโนมัติ ไม่ต้องสมัครบัญชี) แล้วเอาลิงก์ `https://....trycloudflare.com`
ต่อท้ายด้วย `/callback` ไปใส่ Webhook URL ใน LINE Developers Console
ลิงก์จะเปลี่ยนทุกครั้งที่รันใหม่ ต้องแก้ Webhook URL ตามทุกรอบ (หรือใช้ ngrok ตาม USER_GUIDE)

## รันเทสต์

```bat
pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

เทสต์ครอบคลุม parser, การบันทึก, สรุปยอด, ดูรายการ, ลบตามลำดับ, ลบล่าสุด, ข้อความรูปแบบผิด, การแยกข้อมูลตาม user
และ webhook (ตรวจ signature ถูก/ผิด)

## ข้อควรรู้

- ปิดไฟล์ `expenses.xlsx` ใน Excel ก่อนใช้งานบอท ถ้าเปิดค้างไว้ Windows จะล็อกไฟล์
  บอทจะตอบว่าบันทึกไม่สำเร็จ ให้ปิดไฟล์แล้วลองใหม่
- ห้ามเอาไฟล์ `.env` ขึ้น git (ถูกใส่ใน `.gitignore` แล้ว รวมถึงโฟลเดอร์ `data/`)
- ออกแบบสำหรับใช้งานขนาดเล็ก (Excel ไฟล์เดียว เซิร์ฟเวอร์ process เดียว)

## ติดต่อ

github.com/hunhups-hub
