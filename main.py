from data_fetcher import DataFetcher
from signal_processor import SignalProcessor
from notifier import WhatsAppNotifier
from email_notifier import EmailNotifier
from db_manager import DatabaseManager

# NIFTY 50 Indian Stocks (NSE Format)
NSE_TICKERS = [
    "3BBLACKBIO.NS", # 3B BLACKBIO
    "ADANIPORTS.NS", # ADANI PORT
    "BAJAJHLDNG.NS", # BAJAJ HOLDING
    "BHARTIARTL.NS", # AIRTEL
    "BLS.NS",        # BLS INTL
    "BSE.NS",        # BSE LTD
    "CAPLIPOINT.NS", # CAPLIN POINT
    "CONCORDBIO.NS", # CONCORD BIOTECK
    "DABUR.NS",      # DABUR
    "DRREDDY.NS",    # DR REDDY
    "ECLERX.NS",     # ECLERX
    "GANESHBE.NS",   # GANESH BENZOPLAST
    "HAL.NS",        # HAL
    "HDFCBANK.NS",   # HDFC BANK
    "INDIAMART.NS",  # INDIA MART
    "INFY.NS",       # INFOSYS
    "ITBEES.NS",     # ITBEES (ETF)
    "ITC.NS",        # ITC
    "JIOFIN.NS",     # JIO FIN
    "CDSL.NS",       # CDSL
    "CLEAN.NS",      # CLEAN SCIENCE
    "CRISIL.NS",     # CRISIL
    "DEEPINDS.NS",   # DEEP IND
    "DIXON.NS",      # DIXON
    "GANESHHOU.NS",  # GANESH HOUSING
    "HDFCAMC.NS",    # HDFCAMC
    "HLEGLAS.NS",    # HLEGLAS
    "HOMEFIRST.NS",  # HOMEFIRST
    "HUDCO.NS",      # HUDCO
    "IEX.NS",        # IEX
    "INDRAMEDCO.NS", # INDRAMEDCO
    "JENBURPH.BO",   # JENBURPH (Primarily trades on BSE)
    "JUSTDIAL.NS",   # JUST DIAL
    "KFINTECH.NS",   # KFINTECH
    "KNRCON.NS",     # KNRCONST
    "JYOTIRES.BO",   # JYOTI RESIN (Primarily trades on BSE)
    "JYOTHYLAB.NS",  # JYOTI LAB
    "LAOPALA.NS",    # LA OPALA
    "LT.NS",         # LT (Larsen & Toubro)
    "MAPMYINDIA.NS", # MAPMYINDIA
    "MAXHEALTH.NS",  # MAXHEALTH
    "MGL.NS",        # MGL
    "NESCO.NS",      # NESCO
    "OBEROIRLTY.NS", # OBEROI REALITY
    "OFSS.NS",       # OFSS
    "PFC.NS",        # PFC
    "POLYCAB.NS",    # POLYCAB
    "RECLTD.NS",     # RECLTD
    "SANGHVIMOV.NS", # SANGHVI MOVERS
    "SUNTV.NS",      # SUN TV
    "SUPRIYA.NS",    # SUPRIYA LIFE
    "TCS.NS",        # TCS
    "VBL.NS",        # VBL
    "ZYDUSLIFE.NS",  # ZYDUS LIFE
    "ADVENZYMES.NS", # ADVANCE EZMY
    "BCG.NS",        # BCG
    "ZENTEC.NS",     # ZEN TECH
    "LIKHITHA.NS",   # LIKHITHA
    "MAHSEAMLES.NS", # MAHARASHTRA SEAMLESS
    "MANBA.NS",      # MANBA
    "MANYAVAR.NS",   # MANYAVAR
    "MISHTANN.BO",   # MISHTANN
    "MSTCLTD.NS",    # MSTCLTD
    "NAVA.NS",       # NAVA
    "NEWGEN.NS",     # NEWGEN
    "OIL.NS",        # OIL INDIA
    "ORIENTCEM.NS",  # ORIENTCEMENT
    "RAJOOENG.NS",   # RAJOO ENGG
    "REPCOHOME.NS",  # REPCO HOME
    "SAREGAMA.NS",   # SAREGAMA
    "SHAREINDIA.NS", # SHAREINDIA
    "SJS.NS",        # SJS
    "SUYOG.NS",      # SUYOG
    "TIMKEN.NS",     # TIMKEN
    "UNIDT.NS",      # UNIDT
    "WHIRLPOOL.NS",  # WHIRLPOOL
    "WSTCSTPAPR.NS", # WSTCSTPAPR
    "YATHARTH.NS",   # YATHARTH
    "ANTHEM.NS",     #ANTEHM BIOSCIENCES
    "CRAMC.NS",      #CANARA ROBECO ASSET MANAGEMENT
    "CPCAP.NS",      #CP CAPITAL
    "CPEDU.NS",      #CAREER POINT EDUTECH
    "EUROPRATIK.NS", #EURO PRATIK SALES
    "IGIL.NS",       #INTERNATIONAL GEMOLOGICAL INSTITUTE
    "IKS.NS"         #INVENTURUS KNOWLEDGE SOLUTIONS

]
ALL_TICKERS = NSE_TICKERS

def seed_initial_watchlist(db):
    """
    Checks if the database is empty. If it is, it mass-imports 
    your hardcoded ALL_TICKERS list so you don't lose them.
    """
    current_watchlist = db.get_watchlist()
    if not current_watchlist:
        print("[INFO] First run detected. Seeding database with initial tickers...")
        for ticker in ALL_TICKERS:
            # Quickly determine the asset class based on the suffix
            if ticker.endswith(".BO"):
                asset_class = "Indian Stock (BSE)"
            else:
                asset_class = "Indian Stock (NSE)"
            
            db.add_ticker(ticker, asset_class)
        print(f"[SUCCESS] Migrated {len(ALL_TICKERS)} tickers into the database.")

# Inside main.py
def run_daily_market_scan(receiver_email=None):
    db = DatabaseManager()
    
    seed_initial_watchlist(db)
    tracked_assets = db.get_watchlist()
    
    if not tracked_assets:
        print("[INFO] Watchlist is empty.")
        return [] # Return empty list here

    print(f"Initiating Daily Scan for {len(tracked_assets)} Assets...")
    
    fetcher = DataFetcher(tickers=tracked_assets)
    market_data = fetcher.fetch_data(period="1y", interval="1d")
    
    processor = SignalProcessor()
    active_signals = processor.generate_signals(market_data)
    
    if active_signals:
        db.save_signals(active_signals)
    
    if receiver_email:
        try:
            notifier = EmailNotifier(receiver_email=receiver_email) 
            notifier.send_summary(signals=active_signals, interval="1d")
        except Exception as e:
            print(f"[ERROR] Could not send email: {e}")
    else:
        print("[INFO] No receiver_email provided, skipping email notification.")

    # Return the signals so the UI can read them
    return active_signals
  
if __name__ == "__main__":
    run_daily_market_scan()