"""Second art pass: heroes/banners for the rest of the site, cropped from Shannon's approved mockups."""
import sys, os
from PIL import Image, ImageFilter
MOCK = sys.argv[1]; OUT = sys.argv[2]
P = {
 'h001': 'ASC-001_Homepage_Approved/ASC-001_Homepage/01_Mockups/Desktop/ASC-001-01_Desktop.png',
 'h003a': 'ASC-003_Approved_Desktop_Concepts/01_Mockups/Desktop/ASC-003_Design_01.png',
 'h003b': 'ASC-003_Approved_Desktop_Concepts/01_Mockups/Desktop/ASC-003_Design_02.png',
 'h006a': 'ASC-006_Final_Approved/Mockups/ASC-006-01_About_Us_Approved.png',
 'h006c': 'ASC-006_Final_Approved/Mockups/ASC-006-03_Team_Approved.png',
 'h006s': 'ASC-006_Final_Approved/Mockups/ASC-006-05_Safety_Approved.png',
 'h006k': 'ASC-006_Final_Approved/Mockups/ASC-006-07_Contact_Approved.png',
 'h002p': 'ASC-002_Final_Approved/01_Mockups/Desktop/ASC-002-06_Pricing.png',
 'h002m': 'ASC-002_Final_Approved/01_Mockups/Desktop/ASC-002-05_Media.png',
 'v01': 'ASC-010_Final_Approved/Mockups/ASC-010-01_Landing_Approved.png',
 'v02': 'ASC-010_Final_Approved/Mockups/ASC-010-02_Directions_Approved.png',
 'v03': 'ASC-010_Final_Approved/Mockups/ASC-010-03_On_Site_Approved.png',
 'v04': 'ASC-010_Final_Approved/Mockups/ASC-010-04_Lodging_Approved.png',
 'v05': 'ASC-010_Final_Approved/Mockups/ASC-010-05_Local_Activities_Approved.png',
 'v06': 'ASC-010_Final_Approved/Mockups/ASC-010-06_FAQs_Contact_Approved.png',
 'v07': 'ASC-010_Final_Approved/Mockups/ASC-010-07_Weather_Approved.png',
 'v08': 'ASC-010_Final_Approved/Mockups/ASC-010-08_Resources_Approved.png',
 'v11': 'ASC-010_Final_Approved/Mockups/ASC-010-11_First_Time_Approved.png',
 'v12': 'ASC-010_Final_Approved/Mockups/ASC-010-12_Safety_Preparation_Approved.png',
}
CROPS = {
 'hero-home': ('h001', (760, 88, 1536, 470)),
 'hero-asp': ('h006s', (960, 78, 1672, 380)),
 'hero-learn': ('h003b', (720, 62, 1536, 430)),
 'hero-about': ('h006a', (760, 100, 1672, 440)),
 'hero-contact': ('h006k', (900, 84, 1671, 384)),
 'hero-team': ('h006c', (900, 84, 1671, 300)),
 'hero-pricing': ('h002p', (620, 78, 1536, 380)),
 'hero-booking': ('h002m', (640, 78, 1536, 380)),
 'hero-tandem-solo': ('v01', (640, 172, 1199, 420)),
 'hero-asp-selfie': ('h003a', (720, 72, 1536, 428)),
 'banner-onsite': ('v03', (760, 95, 1536, 200)),
 'banner-lodging': ('v04', (860, 78, 1536, 210)),
 'banner-activities': ('v05', (800, 86, 1672, 230)),
 'banner-faq': ('v06', (760, 100, 1440, 230)),
 'banner-weather': ('v07', (860, 80, 1672, 220)),
 'banner-resources': ('v08', (860, 80, 1672, 220)),
 'banner-first': ('v11', (760, 112, 1440, 240)),
 'banner-safety': ('v12', (760, 90, 1440, 240)),
 'card-home-tandem': ('h001', (40, 520, 390, 624)),
 'card-home-learn': ('h001', (412, 520, 760, 624)),
 'card-home-jumpers': ('h001', (778, 520, 1128, 624)),
 'card-home-dz': ('h001', (1150, 520, 1498, 624)),
}
for name, (k, box) in CROPS.items():
    im = Image.open(os.path.join(MOCK, P[k])).convert('RGB').crop(box)
    w, h = im.size
    im = im.resize((w * 2, h * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    im.save(os.path.join(OUT, name + '.jpg'), quality=86, optimize=True, progressive=True)
    print(name, im.size)
