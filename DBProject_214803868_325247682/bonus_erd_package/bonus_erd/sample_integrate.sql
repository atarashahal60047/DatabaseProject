CREATE TABLE Hotel (
    hotel_id INT PRIMARY KEY,
    brand VARCHAR(50)
);

CREATE TABLE Restaurant (
    restaurant_id INT PRIMARY KEY,
    hotel_id INT NOT NULL,
    cuisine VARCHAR(50),
    FOREIGN KEY (hotel_id) REFERENCES Hotel(hotel_id)
);
