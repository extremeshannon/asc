# Booking links moved from Dizio to SkyForge (20261216-070208 UTC)

Every Book now / Book online / Book your jump link that pointed to https://alaska.reservations.dizio.app/
now points to https://skyforgeak.com/dz/alaska-skydive-center/booking (SkyForge Reservations).
Gift certificate links (https://alaska.reservations.dizio.app/giftshop) were NOT changed.

To undo: sed -i 's#https://skyforgeak.com/dz/alaska-skydive-center/booking"#https://alaska.reservations.dizio.app/"#g' <files below>
or restore ~/backups/ASC-before-booking-links-20261216-070208.tgz

Files changed:
- site/asp.html (1 links)
- site/prices.html (1 links)
- site/nav.html (2 links)
- site/index.html (2 links)
- site/about.html (1 links)
- site/visitors/activities.html (1 links)
- site/visitors/resources.html (2 links)
- site/visitors/getting-here.html (1 links)
- site/visitors/first-time.html (2 links)
- site/visitors/safety.html (1 links)
- site/visitors/index.html (1 links)
- site/visitors/lodging.html (1 links)
- site/visitors/on-site.html (1 links)
- site/visitors/faq.html (1 links)
- site/tandem-exit.html (1 links)
- site/booking.html (1 links)
- site/freefall.html (1 links)
- site/tandem.html (3 links)
- site/faq.html (2 links)
- site/canopy-ride.html (1 links)
- site/contact.html (1 links)
- site/footer.html (1 links)
- scripts/art/gen_jumper_pages.py (1 links)
