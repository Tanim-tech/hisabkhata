# HisabKhata 📒
Choto business er bikri, khoroch ar baki rakhar app (Python, Streamlit, SQLite).

## Kivabe chalaben
Python 3.10 ba tar porer version lagbe. Ei folder e terminal khule:

    pip install -r requirements.txt
    python demo_data.py        # optional: banano (fake) data
    streamlit run app.py

Browser e http://localhost:8501 khulbe. Test chalate: `python -m pytest`

## Kon file ki kore
| File | Kaj |
|---|---|
| `khata.py` | Database ar business er niyom |
| `app.py` | Screen: form, table, chart |
| `test_khata.py` | Niyom gulo thik ache kina check kore |
| `demo_data.py` | Try korar jonno fake data |

## Shekhar order
1. `khata.py`: function, `if`, `raise ValueError`, SQL `INSERT` / `SELECT`
2. `test_khata.py`: protita test ki proman kore
3. `app.py`: `khata` er function gulo screen theke kivabe call hoy

## Interview er jonno proshno
- Taka keno poisha te integer hishebe rakha hoyeche?
- `?` diye SQL likhle ki labh?
- `payments` alada table keno?

## Simabaddhota
Ek jon user er local app. Login nei, tai internet e public vabe deploy korben na.
"Sales − expenses" ekta shohoj hishab, pura accounting profit na.

## AI assistance
Ei project AI (Claude) er sahajjo niye banano. Code bujhe na niye nijer banano bole dabi korben na.
