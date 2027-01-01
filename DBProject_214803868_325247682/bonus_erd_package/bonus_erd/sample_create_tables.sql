CREATE TABLE Hotel (
    hotel_id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    city VARCHAR(50)
);

CREATE TABLE Room (
    hotel_id INT NOT NULL,
    room_number VARCHAR(10) NOT NULL,
    beds INT NOT NULL,
    PRIMARY KEY (hotel_id, room_number),
    FOREIGN KEY (hotel_id) REFERENCES Hotel(hotel_id)
);

CREATE TABLE VIPGuest (
    guest_id INT PRIMARY KEY,
    tier VARCHAR(20) NOT NULL,
    FOREIGN KEY (guest_id) REFERENCES Hotel(hotel_id)
);
