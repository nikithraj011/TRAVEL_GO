-- ============================================================
--  TravelGo - MySQL database (travelgo_db)
--  Run:  mysql -u root -p < database/travelgo_db.sql
--  WARNING: this script DROPS and recreates all TravelGo tables.
-- ============================================================
CREATE DATABASE IF NOT EXISTS travelgo_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE travelgo_db;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS packages;
DROP TABLE IF EXISTS destinations;
DROP TABLE IF EXISTS contact_messages;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE users (
  id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
  full_name   VARCHAR(100) NOT NULL,
  email       VARCHAR(120) NOT NULL,
  phone       VARCHAR(20)  NOT NULL,
  password    VARCHAR(255) NOT NULL,              -- Werkzeug password hash, never plain text
  is_active   TINYINT(1)   NOT NULL DEFAULT 1,    -- admin can deactivate an account
  created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_email (email)
) ENGINE=InnoDB;

CREATE TABLE destinations (
  id                 INT UNSIGNED NOT NULL AUTO_INCREMENT,
  name               VARCHAR(100) NOT NULL,
  location           VARCHAR(150) NOT NULL,
  country            VARCHAR(80)  NOT NULL,
  short_description  VARCHAR(255) NOT NULL,
  description        TEXT         NOT NULL,
  image              VARCHAR(255) NULL,           -- file name inside static/images/destinations (or a full URL)
  attractions        TEXT         NULL,           -- one attraction per line
  best_time_to_visit VARCHAR(255) NULL,
  travel_info        TEXT         NULL,
  created_at         TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_destinations_name (name)
) ENGINE=InnoDB;

CREATE TABLE packages (
  id             INT UNSIGNED NOT NULL AUTO_INCREMENT,
  destination_id INT UNSIGNED NOT NULL,
  package_name   VARCHAR(150) NOT NULL,
  category       VARCHAR(50)  NOT NULL,           -- Honeymoon, Family, Adventure, Luxury, Heritage ...
  description    TEXT         NOT NULL,
  duration       INT UNSIGNED NOT NULL,           -- number of days (nights = days - 1)
  price          DECIMAL(10,2) NOT NULL,          -- price per traveler in INR
  image          VARCHAR(255) NULL,               -- optional; destination image is used when empty
  inclusions     TEXT NULL,                       -- one item per line
  exclusions     TEXT NULL,
  itinerary      TEXT NULL,                       -- one day per line: "Day 1: Title - details"
  accommodation  VARCHAR(255) NULL,
  transportation VARCHAR(255) NULL,
  created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_packages_destination (destination_id),
  CONSTRAINT fk_packages_destination FOREIGN KEY (destination_id)
    REFERENCES destinations (id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT chk_packages_price CHECK (price > 0),
  CONSTRAINT chk_packages_duration CHECK (duration > 0)
) ENGINE=InnoDB;

CREATE TABLE bookings (
  id                  INT UNSIGNED NOT NULL AUTO_INCREMENT,
  booking_reference   VARCHAR(30)  NOT NULL,
  user_id             INT UNSIGNED NULL,          -- NULL if the user account was later deleted
  package_id          INT UNSIGNED NULL,          -- NULL if the package was later deleted
  package_name        VARCHAR(150) NOT NULL,      -- snapshot so history survives package edits/deletes
  destination_name    VARCHAR(100) NOT NULL,
  customer_name       VARCHAR(100) NOT NULL,
  email               VARCHAR(120) NOT NULL,
  phone               VARCHAR(20)  NOT NULL,
  number_of_travelers INT UNSIGNED NOT NULL,
  travel_date         DATE         NOT NULL,
  total_price         DECIMAL(12,2) NOT NULL,
  special_requests    TEXT NULL,
  booking_status      ENUM('Pending','Confirmed','Rejected','Cancelled','Cancellation Requested')
                      NOT NULL DEFAULT 'Pending',
  created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_bookings_reference (booking_reference),
  KEY idx_bookings_user (user_id),
  KEY idx_bookings_status (booking_status),
  CONSTRAINT fk_bookings_user FOREIGN KEY (user_id)
    REFERENCES users (id) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT fk_bookings_package FOREIGN KEY (package_id)
    REFERENCES packages (id) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT chk_bookings_travelers CHECK (number_of_travelers BETWEEN 1 AND 20)
) ENGINE=InnoDB;

CREATE TABLE reviews (
  id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
  package_id    INT UNSIGNED NOT NULL,
  user_id       INT UNSIGNED NULL,                -- NULL for sample reviews or deleted accounts
  reviewer_name VARCHAR(100) NOT NULL,
  rating        TINYINT UNSIGNED NOT NULL,
  comment       TEXT NULL,
  created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_reviews_user_package (package_id, user_id),   -- one review per user per package
  CONSTRAINT fk_reviews_package FOREIGN KEY (package_id)
    REFERENCES packages (id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_reviews_user FOREIGN KEY (user_id)
    REFERENCES users (id) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT chk_reviews_rating CHECK (rating BETWEEN 1 AND 5)
) ENGINE=InnoDB;

CREATE TABLE contact_messages (
  id         INT UNSIGNED NOT NULL AUTO_INCREMENT,
  name       VARCHAR(100) NOT NULL,
  email      VARCHAR(120) NOT NULL,
  subject    VARCHAR(150) NOT NULL,
  message    TEXT NOT NULL,
  status     ENUM('New','Read','Replied') NOT NULL DEFAULT 'New',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_messages_status (status)
) ENGINE=InnoDB;


-- ------------------------- SAMPLE DATA -------------------------

INSERT INTO destinations (name, location, country, short_description, description, image, attractions, best_time_to_visit, travel_info) VALUES
('Goa', 'Goa, India', 'India', 'Golden beaches, Portuguese heritage, lively nightlife and fresh seafood on India''s west coast.', 'Goa is India''s most loved beach destination, a small coastal state where sunny shores meet Portuguese-era churches, spice plantations and relaxed village life. North Goa is known for energetic beaches and beach shacks, while South Goa offers quiet, palm-fringed sands and boutique stays.', 'goa.svg', 'Baga and Calangute Beaches
Basilica of Bom Jesus
Fort Aguada
Dudhsagar Waterfalls
Anjuna Flea Market
Palolem Beach', 'November to February (pleasant weather, peak beach season)', 'Nearest airport: Dabolim (GOI) / Mopa (GOX). Local travel: pre-paid taxis, rented scooters. Currency: INR. Carry sunscreen and light cotton clothes.'),
('Manali', 'Himachal Pradesh, India', 'India', 'Snow-capped Himalayan peaks, pine forests, river valleys and adventure sports.', 'Set in the Beas river valley, Manali is a favourite hill station for honeymooners, families and adventure seekers. Enjoy snow at Solang Valley and Rohtang Pass, soak in hot springs at Vashisht, and wander through deodar forests and old Himalayan villages.', 'manali.svg', 'Solang Valley
Rohtang Pass
Hadimba Devi Temple
Old Manali
Vashisht Hot Springs
Atal Tunnel', 'March to June for pleasant weather; December to February for snow', 'Nearest airport: Bhuntar (KUU), about 50 km. Roads can close in heavy snow. Carry warm clothing and valid ID for permits at Rohtang.'),
('Kerala', 'Kerala, India', 'India', 'Tranquil backwaters, tea hills, spice gardens and Ayurvedic wellness in God''s Own Country.', 'Kerala blends lush green hills, palm-lined beaches and a famous network of backwaters. Stay on a traditional houseboat in Alleppey, trek through the tea gardens of Munnar, spot elephants in Thekkady and enjoy a relaxing Ayurvedic massage.', 'kerala.svg', 'Alleppey Backwaters
Munnar Tea Gardens
Periyar Wildlife Sanctuary
Kovalam Beach
Fort Kochi
Kathakali performance', 'September to March (cool and green after monsoon)', 'Nearest airports: Kochi (COK) and Thiruvananthapuram (TRV). Houseboat check-in is usually around noon. Light cottons and an umbrella are useful.'),
('Jaipur', 'Rajasthan, India', 'India', 'The Pink City of royal palaces, grand forts, vibrant bazaars and Rajasthani culture.', 'Jaipur, the capital of Rajasthan, is a UNESCO World Heritage city of rose-pink buildings, majestic forts and bustling bazaars. Discover the Amber Fort, the City Palace and Hawa Mahal, shop for block prints and jewellery, and enjoy a traditional Rajasthani thali.', 'jaipur.svg', 'Amber Fort
City Palace
Hawa Mahal
Jantar Mantar
Nahargarh Fort
Johari Bazaar', 'October to March (cool, comfortable days)', 'Nearest airport: Jaipur International (JAI). Best explored by private car with driver. Dress modestly at temples and palaces.'),
('Ooty', 'Tamil Nadu, India', 'India', 'The Queen of Hill Stations: tea estates, rose gardens and a heritage toy train.', 'Ooty (Udhagamandalam) sits in the Nilgiri Hills at over 2,200 metres. Known for cool weather, eucalyptus forests, botanical gardens and the UNESCO-listed Nilgiri Mountain Railway, it is a gentle and refreshing getaway for families and couples.', 'ooty.svg', 'Ooty Botanical Garden
Ooty Lake
Doddabetta Peak
Nilgiri Mountain Railway
Coonoor Sim''s Park
Pykara Falls', 'October to June (pleasant and cool)', 'Nearest airport: Coimbatore (CJB), about 90 km. Carry light woollens as evenings are chilly.'),
('Kashmir', 'Jammu & Kashmir, India', 'India', 'Paradise on Earth with Dal Lake shikaras, Mughal gardens and alpine meadows.', 'Kashmir''s valley of meadows, lakes and snow-capped peaks has inspired poets for centuries. Float on a shikara across Dal Lake, wander through Mughal gardens, ride the gondola at Gulmarg and discover the green valleys of Pahalgam and Sonamarg.', 'kashmir.svg', 'Dal Lake Shikara Ride
Gulmarg Gondola
Pahalgam Valley
Sonamarg
Mughal Gardens
Houseboat Stay', 'April to October for sightseeing; December to February for snow', 'Nearest airport: Srinagar (SXR). Carry a valid photo ID. Check current travel advisories before departure; itineraries may change for safety.'),
('Dubai', 'Dubai, United Arab Emirates', 'United Arab Emirates', 'Futuristic skyline, desert safaris, luxury shopping and world-class attractions.', 'Dubai mixes record-breaking architecture with golden desert dunes. Visit the Burj Khalifa, shop in mega malls, cruise the Marina and ride a 4x4 across the Arabian desert followed by a BBQ dinner under the stars.', 'dubai.svg', 'Burj Khalifa
Desert Safari
Dubai Mall and Fountain
Palm Jumeirah
Dubai Marina Cruise
Museum of the Future', 'November to March (comfortable weather)', 'Indian passport holders need a UAE visa (we can help arrange it). Currency: AED. Dress modestly in public places and religious sites.'),
('Bali', 'Bali, Indonesia', 'Indonesia', 'Island of temples, rice terraces, surf beaches and wellness retreats.', 'Bali is a tropical island known for its warm hospitality, spiritual temples, emerald rice terraces and cliff-top beaches. Watch the sunset at Uluwatu, explore the art town of Ubud and unwind with a traditional Balinese massage.', 'bali.svg', 'Tegallalang Rice Terraces
Uluwatu Temple
Ubud Monkey Forest
Tanah Lot
Nusa Penida
Seminyak Beach', 'April to October (dry season)', 'Indian passport holders can get Visa on Arrival (fee applies). Currency: IDR. Scooters are popular but require an international licence.'),
('Paris', 'Paris, France', 'France', 'The City of Light: the Eiffel Tower, world-class museums, cafes and romance.', 'Paris is the capital of art, fashion and romance. Climb the Eiffel Tower, stroll along the Seine, admire the Mona Lisa at the Louvre and enjoy buttery croissants in a pavement cafe. Day trips to Versailles bring royal history to life.', 'paris.svg', 'Eiffel Tower
Louvre Museum
Notre-Dame Cathedral
Montmartre and Sacre-Coeur
Palace of Versailles
Seine River Cruise', 'April to June and September to October (mild weather)', 'A Schengen visa is required for Indian passport holders and must be arranged well in advance. Currency: EUR. Metro and walking are the best ways around.'),
('Singapore', 'Singapore', 'Singapore', 'A clean, green city-state of gardens, theme parks, food and skyline views.', 'Singapore is a compact, easy-to-explore city full of futuristic gardens, family attractions and incredible street food. Visit Gardens by the Bay, take a night safari, spend a day at Sentosa and eat your way through the hawker centres.', 'singapore.svg', 'Gardens by the Bay
Sentosa Island
Universal Studios Singapore
Night Safari
Marina Bay Sands
Hawker Centres', 'February to April (less rain)', 'Indian passport holders need an eVisa. Currency: SGD. Public transport (MRT) is excellent and safe.');

INSERT INTO packages (destination_id, package_name, category, description, duration, price, image, inclusions, exclusions, itinerary, accommodation, transportation) VALUES
(1, 'Goa Beach Escape', 'Family', 'Relax on Goa''s best beaches with heritage tours and a sunset cruise. A balanced mix of leisure and sightseeing.', 4, 14999, NULL, 'Sunset river cruise
Hotel stay with daily breakfast
Airport / station pick-up and drop
Private air-conditioned cab for sightseeing
All sightseeing as per itinerary
Driver allowance, tolls and parking
Applicable hotel taxes', 'Flights or train tickets to the destination
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Optional activities and entry fees not listed
Travel insurance', 'Day 1: Arrival in Goa - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Beach hopping in North Goa - Spend the day at Calangute, Baga and Candolim beaches with free time for water sports.
Day 3: Old Goa heritage tour - Visit the Basilica of Bom Jesus, Se Cathedral and the Latin Quarter of Fontainhas.
Day 4: Departure - Breakfast, check-out and transfer for your onward journey.', '3 nights in a 3-star beach-side resort', 'Private cab for all transfers and sightseeing'),
(1, 'Goa Party and Water Sports', 'Adventure', 'Five fun-filled days with water sports, beach clubs and nightlife, plus a Dudhsagar excursion.', 5, 21999, NULL, 'Water sports combo (parasailing, banana boat)
Dudhsagar jeep safari
Hotel stay with daily breakfast
Airport / station pick-up and drop
Private air-conditioned cab for sightseeing
All sightseeing as per itinerary
Driver allowance, tolls and parking
Applicable hotel taxes', 'Flights or train tickets to the destination
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Optional activities and entry fees not listed
Travel insurance', 'Day 1: Arrival in Goa - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: South Goa leisure day - Relax at Colva and Palolem beaches and visit local spice farms.
Day 3: Dudhsagar excursion - Take a jeep safari to the spectacular four-tiered Dudhsagar waterfalls.
Day 4: Markets and cafes - Shop at Anjuna flea market and enjoy Goan cuisine at a beachside cafe.
Day 5: Departure - Breakfast, check-out and transfer for your onward journey.', '4 nights in a 4-star resort near Baga', 'Private cab and scooter rental assistance'),
(2, 'Manali Snow Retreat', 'Adventure', 'Snow activities at Solang Valley, Himalayan views and cosy mountain evenings.', 5, 18999, NULL, 'Solang Valley activity pass
Heater in room
Hotel stay with daily breakfast
Airport / station pick-up and drop
Private air-conditioned cab for sightseeing
All sightseeing as per itinerary
Driver allowance, tolls and parking
Applicable hotel taxes', 'Flights or train tickets to the destination
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Optional activities and entry fees not listed
Travel insurance', 'Day 1: Arrival in Manali - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Local sightseeing - Visit Hadimba Temple, Manu Temple and the Tibetan monastery, then stroll down Mall Road.
Day 3: Solang Valley adventure - Try snow activities, paragliding or zorbing depending on the season.
Day 4: Rohtang Pass / Atal Tunnel - Day trip to the high-altitude pass or through the Atal Tunnel to Sissu (subject to weather permits).
Day 5: Departure - Breakfast, check-out and transfer for your onward journey.', '4 nights in a 3-star hotel with mountain view', 'Volvo / private cab from Delhi or Chandigarh'),
(2, 'Manali and Shimla Honeymoon', 'Honeymoon', 'Romantic hill-station circuit with candle-light dinner, flower bed decoration and scenic drives.', 7, 27999, NULL, 'Candle-light dinner
Honeymoon room decoration
Hotel stay with daily breakfast
Airport / station pick-up and drop
Private air-conditioned cab for sightseeing
All sightseeing as per itinerary
Driver allowance, tolls and parking
Applicable hotel taxes', 'Flights or train tickets to the destination
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Optional activities and entry fees not listed
Travel insurance', 'Day 1: Arrival in Manali - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Rohtang Pass / Atal Tunnel - Day trip to the high-altitude pass or through the Atal Tunnel to Sissu (subject to weather permits).
Day 3: Old Manali and Vashisht - Explore cafes in Old Manali and relax at the Vashisht hot springs.
Day 4: Naggar Castle and art gallery - Drive to the historic Naggar Castle and the Roerich Art Gallery.
Day 5: Beas river rafting - Enjoy river rafting and a bonfire evening with local music.
Day 6: Local sightseeing - Visit Hadimba Temple, Manu Temple and the Tibetan monastery, then stroll down Mall Road.
Day 7: Departure - Breakfast, check-out and transfer for your onward journey.', '6 nights in premium hotels (Shimla 2N, Manali 4N)', 'Private sedan for the full circuit'),
(3, 'Kerala Backwater Bliss', 'Honeymoon', 'Munnar hills and a private Alleppey houseboat stay, perfect for couples.', 5, 24999, NULL, 'Private houseboat with all meals
Ayurvedic massage (30 min)
Hotel stay with daily breakfast
Airport / station pick-up and drop
Private air-conditioned cab for sightseeing
All sightseeing as per itinerary
Driver allowance, tolls and parking
Applicable hotel taxes', 'Flights or train tickets to the destination
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Optional activities and entry fees not listed
Travel insurance', 'Day 1: Arrival in Kerala - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Drive to Munnar - Scenic drive through waterfalls and spice plantations to the misty tea hills.
Day 3: Munnar tea country - Visit Eravikulam National Park, a tea museum and Mattupetty Dam.
Day 4: Thekkady wildlife - Spice plantation walk and a boat ride at Periyar Wildlife Sanctuary.
Day 5: Departure - Breakfast, check-out and transfer for your onward journey.', '3 nights hotels + 1 night deluxe houseboat', 'Private AC car with driver'),
(3, 'Munnar and Thekkady Family Tour', 'Family', 'Tea gardens, wildlife and the backwaters, designed for family comfort.', 6, 26999, NULL, 'Periyar boat ride
Spice plantation tour
Hotel stay with daily breakfast
Airport / station pick-up and drop
Private air-conditioned cab for sightseeing
All sightseeing as per itinerary
Driver allowance, tolls and parking
Applicable hotel taxes', 'Flights or train tickets to the destination
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Optional activities and entry fees not listed
Travel insurance', 'Day 1: Arrival in Kerala - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Kochi sightseeing - See the Chinese fishing nets, Mattancherry Palace and Jew Town; evening Kathakali show.
Day 3: Drive to Munnar - Scenic drive through waterfalls and spice plantations to the misty tea hills.
Day 4: Munnar tea country - Visit Eravikulam National Park, a tea museum and Mattupetty Dam.
Day 5: Thekkady wildlife - Spice plantation walk and a boat ride at Periyar Wildlife Sanctuary.
Day 6: Departure - Breakfast, check-out and transfer for your onward journey.', '5 nights in family-friendly resorts', 'Private AC van with driver'),
(4, 'Royal Rajasthan Heritage', 'Heritage', 'Palaces, forts and bazaars of the Pink City with a folk dinner experience.', 4, 16999, NULL, 'Rajasthani folk dinner
Monument entry tickets
Hotel stay with daily breakfast
Airport / station pick-up and drop
Private air-conditioned cab for sightseeing
All sightseeing as per itinerary
Driver allowance, tolls and parking
Applicable hotel taxes', 'Flights or train tickets to the destination
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Optional activities and entry fees not listed
Travel insurance', 'Day 1: Arrival in Jaipur - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Amber Fort and Jal Mahal - Elephant-free fort tour, Sheesh Mahal and a photo stop at Jal Mahal.
Day 3: City Palace and Jantar Mantar - Tour the royal residence, museum and the astronomical observatory.
Day 4: Departure - Breakfast, check-out and transfer for your onward journey.', '3 nights in a heritage-style hotel', 'Private AC cab with driver'),
(5, 'Ooty and Coonoor Hill Break', 'Family', 'A cool escape with toy-train ride, tea factory visit and garden walks.', 4, 13999, NULL, 'Nilgiri toy train ticket
Tea factory visit
Hotel stay with daily breakfast
Airport / station pick-up and drop
Private air-conditioned cab for sightseeing
All sightseeing as per itinerary
Driver allowance, tolls and parking
Applicable hotel taxes', 'Flights or train tickets to the destination
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Optional activities and entry fees not listed
Travel insurance', 'Day 1: Arrival in Ooty - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Ooty town sightseeing - Botanical Garden, Rose Garden and boating at Ooty Lake.
Day 3: Doddabetta and tea factory - Panoramic views from Doddabetta Peak and a guided tea factory visit.
Day 4: Departure - Breakfast, check-out and transfer for your onward journey.', '3 nights in a hill-view hotel', 'Private cab from Coimbatore'),
(6, 'Kashmir Paradise', 'Honeymoon', 'Shikara rides, Gulmarg gondola and Pahalgam valleys with a houseboat night.', 6, 32999, NULL, 'Dal Lake shikara ride
1 night on a houseboat
Gulmarg gondola phase 1
Hotel stay with daily breakfast
Airport / station pick-up and drop
Private air-conditioned cab for sightseeing
All sightseeing as per itinerary
Driver allowance, tolls and parking
Applicable hotel taxes', 'Flights or train tickets to the destination
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Optional activities and entry fees not listed
Travel insurance', 'Day 1: Arrival in Kashmir - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Srinagar local sightseeing - Mughal Gardens (Nishat, Shalimar) and an evening shikara ride on Dal Lake.
Day 3: Gulmarg excursion - Drive to Gulmarg for the Gondola cable car and meadow views.
Day 4: Pahalgam valley - Visit Betaab Valley, Aru Valley and the Lidder river.
Day 5: Sonamarg day trip - Travel to the ''Meadow of Gold'' and see the Thajiwas glacier (pony ride optional).
Day 6: Departure - Breakfast, check-out and transfer for your onward journey.', '3 nights hotel + 2 nights houseboat', 'Private cab throughout the trip'),
(6, 'Kashmir Adventure Trail', 'Adventure', 'Meadow treks, river camps and snow activities for active travellers.', 7, 38999, NULL, 'Guided half-day trek
Pony rides at Sonamarg
Hotel stay with daily breakfast
Airport / station pick-up and drop
Private air-conditioned cab for sightseeing
All sightseeing as per itinerary
Driver allowance, tolls and parking
Applicable hotel taxes', 'Flights or train tickets to the destination
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Optional activities and entry fees not listed
Travel insurance', 'Day 1: Arrival in Kashmir - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Gulmarg excursion - Drive to Gulmarg for the Gondola cable car and meadow views.
Day 3: Pahalgam valley - Visit Betaab Valley, Aru Valley and the Lidder river.
Day 4: Sonamarg day trip - Travel to the ''Meadow of Gold'' and see the Thajiwas glacier (pony ride optional).
Day 5: Houseboat and old city - Overnight on a traditional houseboat; visit Shankaracharya Temple and old-city markets.
Day 6: Doodhpathri visit - Day excursion to the scenic meadows of Doodhpathri.
Day 7: Departure - Breakfast, check-out and transfer for your onward journey.', '6 nights in hotels and a camp', 'Private SUV with experienced driver'),
(7, 'Dubai Dazzle', 'Luxury', 'Skyline views, desert safari and a marina dhow dinner, all in comfort.', 5, 58999, NULL, 'Burj Khalifa ticket (124th floor)
Desert safari with BBQ dinner
Dhow cruise dinner
Hotel stay with daily breakfast
Airport transfers (private or shared)
Sightseeing as per itinerary with entry tickets
Visa assistance
English-speaking guide on selected tours
Applicable hotel taxes', 'International airfare
Visa fees (unless stated)
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Travel insurance
Optional tours not listed', 'Day 1: Arrival in Dubai - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Dubai city tour - Jumeirah Mosque, Burj Al Arab photo stop, Palm Jumeirah and Atlantis views.
Day 3: Burj Khalifa and Dubai Mall - Visit the observation deck and watch the Dubai Fountain show.
Day 4: Desert safari with BBQ dinner - Dune bashing, camel ride, henna and a live cultural show.
Day 5: Departure - Breakfast, check-out and transfer for your onward journey.', '4 nights in a 4-star hotel near Downtown', 'Private airport and city transfers'),
(7, 'Dubai Family Fun', 'Family', 'Theme parks, aquarium and desert fun for the whole family.', 6, 64999, NULL, 'Theme park entry
Dubai Aquarium ticket
Desert safari
Hotel stay with daily breakfast
Airport transfers (private or shared)
Sightseeing as per itinerary with entry tickets
Visa assistance
English-speaking guide on selected tours
Applicable hotel taxes', 'International airfare
Visa fees (unless stated)
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Travel insurance
Optional tours not listed', 'Day 1: Arrival in Dubai - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Burj Khalifa and Dubai Mall - Visit the observation deck and watch the Dubai Fountain show.
Day 3: Desert safari with BBQ dinner - Dune bashing, camel ride, henna and a live cultural show.
Day 4: Dhow cruise at Marina - Dinner cruise with skyline views.
Day 5: Abu Dhabi day trip - Sheikh Zayed Grand Mosque and Ferrari World (optional).
Day 6: Departure - Breakfast, check-out and transfer for your onward journey.', '5 nights in a family hotel with kids'' facilities', 'Private van transfers'),
(8, 'Bali Island Romance', 'Honeymoon', 'Cliff-top sunsets, a private pool villa and spa time in Ubud and Seminyak.', 6, 52999, NULL, 'Private pool villa (2 nights)
Couple spa session
Romantic Jimbaran dinner
Hotel stay with daily breakfast
Airport transfers (private or shared)
Sightseeing as per itinerary with entry tickets
Visa assistance
English-speaking guide on selected tours
Applicable hotel taxes', 'International airfare
Visa fees (unless stated)
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Travel insurance
Optional tours not listed', 'Day 1: Arrival in Bali - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Kintamani and Ubud - Visit Tegenungan waterfall, Tegallalang rice terraces and Kintamani volcano viewpoint.
Day 3: Ubud culture - Monkey Forest, Ubud Palace, art markets and a traditional dance show.
Day 4: Nusa Penida island - Speedboat to Kelingking Beach and Angel''s Billabong (conditions permitting).
Day 5: Uluwatu and Jimbaran - Clifftop temple at sunset and seafood dinner on Jimbaran beach.
Day 6: Departure - Breakfast, check-out and transfer for your onward journey.', '5 nights in boutique villas (Ubud + Seminyak)', 'Private car with driver'),
(8, 'Bali Adventure and Culture', 'Adventure', 'Waterfalls, volcano views, Nusa Penida and cultural shows.', 7, 61999, NULL, 'Nusa Penida day tour
Ubud swing and rice terrace pass
Water sports
Hotel stay with daily breakfast
Airport transfers (private or shared)
Sightseeing as per itinerary with entry tickets
Visa assistance
English-speaking guide on selected tours
Applicable hotel taxes', 'International airfare
Visa fees (unless stated)
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Travel insurance
Optional tours not listed', 'Day 1: Arrival in Bali - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Nusa Penida island - Speedboat to Kelingking Beach and Angel''s Billabong (conditions permitting).
Day 3: Uluwatu and Jimbaran - Clifftop temple at sunset and seafood dinner on Jimbaran beach.
Day 4: Water sports at Tanjung Benoa - Parasailing, banana boat and jet ski options.
Day 5: Seminyak relaxation - Beach time, cafes and an optional Balinese spa treatment.
Day 6: Kintamani and Ubud - Visit Tegenungan waterfall, Tegallalang rice terraces and Kintamani volcano viewpoint.
Day 7: Departure - Breakfast, check-out and transfer for your onward journey.', '6 nights in 4-star hotels', 'Private car and speedboat transfers'),
(9, 'Paris City of Lights', 'Luxury', 'Seven days of art, architecture, cuisine and gardens, including Versailles.', 7, 124999, NULL, 'Eiffel Tower summit ticket
Seine river cruise
Louvre skip-the-line ticket
Versailles day trip
Hotel stay with daily breakfast
Airport transfers (private or shared)
Sightseeing as per itinerary with entry tickets
Visa assistance
English-speaking guide on selected tours
Applicable hotel taxes', 'International airfare
Visa fees (unless stated)
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Travel insurance
Optional tours not listed', 'Day 1: Arrival in Paris - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: Eiffel Tower and Seine cruise - Visit the Eiffel Tower and enjoy an evening river cruise.
Day 3: Louvre and Tuileries - Guided Louvre visit, then a walk through the Tuileries Garden and Champs-Elysees.
Day 4: Versailles day trip - Tour the Palace of Versailles and its grand gardens.
Day 5: Montmartre and Sacre-Coeur - Artists'' square, Sacre-Coeur and a cafe lunch.
Day 6: Notre-Dame and Latin Quarter - Explore Ile de la Cite, Sainte-Chapelle and the Latin Quarter.
Day 7: Departure - Breakfast, check-out and transfer for your onward journey.', '6 nights in a 4-star central hotel', 'Metro pass and airport transfers'),
(10, 'Singapore Fun Getaway', 'Family', 'Gardens, Sentosa and Universal Studios with plenty of family time.', 5, 67999, NULL, 'Universal Studios ticket
Gardens by the Bay entry
Sentosa cable car
Hotel stay with daily breakfast
Airport transfers (private or shared)
Sightseeing as per itinerary with entry tickets
Visa assistance
English-speaking guide on selected tours
Applicable hotel taxes', 'International airfare
Visa fees (unless stated)
Lunch and dinner unless mentioned
Personal expenses, tips and shopping
Travel insurance
Optional tours not listed', 'Day 1: Arrival in Singapore - Meet our representative, transfer to the hotel and relax. Evening at leisure.
Day 2: City highlights - Merlion Park, Marina Bay Sands views and Gardens by the Bay light show.
Day 3: Sentosa Island - Cable car, beaches, Madame Tussauds and the Wings of Time show.
Day 4: Universal Studios - Full-day theme park fun for all ages.
Day 5: Departure - Breakfast, check-out and transfer for your onward journey.', '4 nights in a 4-star city hotel', 'MRT pass and airport transfers');

-- Demo traveller account for testing:  demo@travelgo.com / Demo@1234  (delete before real use)

INSERT INTO users (full_name, email, phone, password) VALUES ('Demo Traveller', 'demo@travelgo.com', '9876543210', 'scrypt:32768:8:1$T5jkK80NhxEjvaVg$c9eec76b21e602f299b5de40be3dba164dbf8d766c8f039be711163e2ec9c811dea4e2cb011e8dbf773d9f72504bf13fe3f27463f703d663baaf4a213f1c50c7');

INSERT INTO bookings (booking_reference, user_id, package_id, package_name, destination_name, customer_name, email, phone, number_of_travelers, travel_date, total_price, special_requests, booking_status) VALUES
('TG-DEMO-0001', 1, 1, 'Goa Beach Escape', 'Goa', 'Demo Traveller', 'demo@travelgo.com', '9876543210', 2, DATE_ADD(CURDATE(), INTERVAL 30 DAY), 29998, 'Sea-facing room if possible.', 'Pending'),
('TG-DEMO-0002', 1, 5, 'Kerala Backwater Bliss', 'Kerala', 'Demo Traveller', 'demo@travelgo.com', '9876543210', 2, DATE_ADD(CURDATE(), INTERVAL 60 DAY), 49998, 'Honeymoon decoration please.', 'Confirmed'),
('TG-DEMO-0003', 1, 8, 'Ooty and Coonoor Hill Break', 'Ooty', 'Demo Traveller', 'demo@travelgo.com', '9876543210', 4, DATE_ADD(CURDATE(), INTERVAL -45 DAY), 55996, NULL, 'Confirmed');

INSERT INTO contact_messages (name, email, subject, message, status) VALUES
('Aarav Mehta', 'aarav@example.com', 'Group booking for Kerala', 'Hello, we are a group of 12 friends. Do you offer group discounts on the Kerala Backwater package?', 'New'),
('Sneha Kapoor', 'sneha@example.com', 'Visa help for Bali', 'Could you tell me whether the Bali package includes visa on arrival assistance?', 'Read');

INSERT INTO reviews (package_id, user_id, reviewer_name, rating, comment) VALUES
(8, 1, 'Demo Traveller', 4, 'Lovely cool weather and the toy train ride was a highlight. Hotel was a bit far from the lake.'),
(1, NULL, 'Priya Nair', 5, 'Great beaches and a smooth trip. The sunset cruise was the best part.'),
(5, NULL, 'Rahul Verma', 5, 'The houseboat night was unforgettable and the Munnar leg was beautiful.'),
(5, NULL, 'Sana Sheikh', 4, 'Well organised itinerary. Roads in Munnar were slow but worth it.');
