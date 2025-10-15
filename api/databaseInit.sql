CREATE DATABASE vergiss_mein_nicht;

USE vergiss_mein_nicht;

CREATE TABLE weather(
	log_id int PRIMARY KEY AUTO_INCREMENT,
	temperature float,
	humidity float,
	created_at datetime,
	INDEX(created_at)
);

CREATE TABLE storage_bowl(
	log_id int PRIMARY KEY AUTO_INCREMENT,
	storage_bowl_weight float,
	created_at datetime,
	INDEX(created_at)
);

CREATE TABLE entrance_log(
	log_id int PRIMARY KEY AUTO_INCREMENT,
	created_at datetime,
	INDEX(created_at)
);

CREATE TABLE setup(
	primary_key boolean PRIMARY KEY,
	default_distance float,
	jacket_trigger_temperature float,
	rain_jacket_trigger_humidity float,
	resting_weight float,
	delay_after_movement_detected_ms int
);

INSERT INTO setup VALUES (true, 300, 14, 90, 50, 120000);
CREATE USER 'dashboard_user'@'localhost' IDENTIFIED BY 'dashboard_user';
GRANT SELECT ON vergiss_mein_nicht.* TO 'dashboard_user'@'localhost';
GRANT UPDATE ON vergiss_mein_nicht.setup TO 'dashboard_user'@'localhost';
FLUSH PRIVILEGES;
