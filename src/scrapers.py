from enum import Enum

from src.scrape_consensys import ScrapeConsensys
from src.scrape_base import ScrapeBase
from src.scrape_coinbase import ScrapeCoinbase
from src.scrape_ripple import ScrapeRipple
from src.scrape_smartrecruiters import ScrapeSmartrecruiters
from src.scrape_workable import ScrapeWorkable
from src.scrape_ashbyhq import ScrapeAshbyhq
from src.scrape_circle import ScrapeCircle
from src.scrape_greenhouse import ScrapeGreenhouse
from src.scrape_lever import ScrapeLever
from src.scrape_robinhood import ScrapeRobinhood
from src.scrape_sygnum import ScrapeSygnum
from src.scrape_lmax import ScrapeLmax
from src.scrape_nebius import ScrapeNebius
from src.scrape_revolut_people import ScrapeRevolutPeople
from src.scrape_c3 import ScrapeC3
from src.scrape_gem import ScrapeGem
from src.scrape_bitcoinsuisse import ScrapeBitcoinSuisse
from src.scrape_gemini import ScrapeGemini
from src.scrape_kula import ScrapeKula
from src.scrape_world import ScrapeWorld
from src.scrape_avara import ScrapeAvara
from src.scrape_recruitee import ScrapeRecruitee
from src.scrape_rippling import ScrapeRippling
from src.scrape_helsing import ScrapeHelsing
from src.scrape_cursor import ScrapeCursor
from src.scrape_google_careers import ScrapeGoogleCareers
from src.scrape_dayforce import ScrapeDayforce
from src.scrape_revolut import ScrapeRevolut
from src.scrape_binance import ScrapeBinance
from src.scrape_gate import ScrapeGate
from src.scrape_ethena_labs import ScrapeEthenaLabs
from src.scrape_fireblocks import ScrapeFireblocks
from src.scrape_radical_ai import ScrapeRadicalAI
from src.scrape_workato import ScrapeWorkato
from src.scrape_oxylabs import ScrapeOxylabs
from src.scrape_fundamental_labs import ScrapeFundamentalLabs
from src.scrape_hightouch import ScrapeHightouch
from src.scrape_rentec import ScrapeRentec
from src.scrape_zcash_names import ScrapeZcashNames
from src.scrape_ayar_labs import ScrapeAyarLabs
from src.scrape_spacex import ScrapeSpaceX
from src.scrape_teamtailor import ScrapeTeamtailor
from src.scrape_bamboohr import ScrapeBambooHR
from src.scrape_intrinsic import ScrapeIntrinsic
from src.scrape_jane_street import ScrapeJaneStreet
from src.scrape_atlassian import ScrapeAtlassian
from src.scrape_hibob import ScrapeHiBob
from src.scrape_lm_studio import ScrapeLMStudio
from src.scrape_tether import ScrapeTether
from src.scrape_point72 import ScrapePoint72
from src.scrape_lumenalta import ScrapeLumenalta
from src.scrape_comeet import ScrapeComeet

class Scrapers:
    ROBINHOOD = ScrapeRobinhood
    CIRCLE = ScrapeCircle
    GEMINI = ScrapeGemini
    SYGNUM = ScrapeSygnum
    LEVER = ScrapeLever
    ASHBYHQ = ScrapeAshbyhq
    GREENHOUSE = ScrapeGreenhouse
    SMARTRECRUITERS = ScrapeSmartrecruiters
    WORKABLE = ScrapeWorkable
    COINBASE = ScrapeCoinbase
    BASE = ScrapeBase
    RIPPLE = ScrapeRipple
    LMAX = ScrapeLmax
    NEBIUS = ScrapeNebius
    REVOLUT_PEOPLE = ScrapeRevolutPeople
    C3 = ScrapeC3
    GEM = ScrapeGem
    BITCOINSUISSE = ScrapeBitcoinSuisse
    KULA = ScrapeKula
    WORLDCOIN = ScrapeWorld
    AVARA = ScrapeAvara
    CONSENSYS = ScrapeConsensys
    RECRUITEE = ScrapeRecruitee
    RIPPLING = ScrapeRippling
    HELSING = ScrapeHelsing
    CURSOR = ScrapeCursor
    GOOGLE_CAREERS = ScrapeGoogleCareers
    DAYFORCE = ScrapeDayforce
    REVOLUT = ScrapeRevolut
    BINANCE = ScrapeBinance
    GATE = ScrapeGate
    ETHENA_LABS = ScrapeEthenaLabs
    FIREBLOCKS = ScrapeFireblocks
    RADICAL_AI = ScrapeRadicalAI
    NODI = ScrapeRadicalAI
    WORKATO = ScrapeWorkato
    OXYLABS = ScrapeOxylabs
    FUNDAMENTAL_LABS = ScrapeFundamentalLabs
    HIGHTOUCH = ScrapeHightouch
    RENTEC = ScrapeRentec
    ZCASH_NAMES = ScrapeZcashNames
    AYAR_LABS = ScrapeAyarLabs
    SPACEX = ScrapeSpaceX
    TEAMTAILOR = ScrapeTeamtailor
    BAMBOOHR = ScrapeBambooHR
    INTRINSIC = ScrapeIntrinsic
    JANE_STREET = ScrapeJaneStreet
    ATLASSIAN = ScrapeAtlassian
    HIBOB = ScrapeHiBob
    LM_STUDIO = ScrapeLMStudio
    TETHER = ScrapeTether
    POINT72 = ScrapePoint72
    LUMENALTA = ScrapeLumenalta
    COMEET = ScrapeComeet
