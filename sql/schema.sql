CREATE TABLE IF NOT EXISTS observed (
  customer INTEGER NOT NULL,
  restaurant INTEGER NOT NULL,
  month VARCHAR(40) NOT NULL,
  orders INTEGER NOT NULL,
  PRIMARY KEY (customer, restaurant, month)
);
CREATE TABLE IF NOT EXISTS campaigns (
  campaign VARCHAR(40) NOT NULL,
  month VARCHAR(40) NOT NULL,
  channel VARCHAR(40) NOT NULL,
  clicks INTEGER NOT NULL,
  impressions INTEGER NOT NULL,
  spend INTEGER NOT NULL,
  PRIMARY KEY (campaign)
);
CREATE TABLE IF NOT EXISTS sessions (
  sid INTEGER NOT NULL,
  buyer INTEGER NOT NULL,
  started DATETIME NOT NULL,
  day VARCHAR(40) NOT NULL,
  month VARCHAR(40) NOT NULL,
  channel VARCHAR(40) NOT NULL,
  campaign VARCHAR(40) NOT NULL,
  depth INTEGER NOT NULL,
  purchase INTEGER NOT NULL,
  segment VARCHAR(40) NOT NULL,
  acquired INTEGER NOT NULL,
  PRIMARY KEY (sid),
  FOREIGN KEY (campaign) REFERENCES campaigns(campaign)
);
CREATE TABLE IF NOT EXISTS events (
  sid INTEGER NOT NULL,
  step INTEGER NOT NULL,
  stage VARCHAR(40) NOT NULL,
  stamp DATETIME NOT NULL,
  PRIMARY KEY (sid, step),
  FOREIGN KEY (sid) REFERENCES sessions(sid)
);
CREATE TABLE IF NOT EXISTS orders (
  sid INTEGER NOT NULL,
  placed DATETIME NOT NULL,
  delivered DATETIME,
  status VARCHAR(40) NOT NULL,
  zone VARCHAR(40) NOT NULL,
  rid INTEGER NOT NULL,
  amount INTEGER NOT NULL,
  discount INTEGER NOT NULL,
  minutes FLOAT,
  gross INTEGER NOT NULL,
  net INTEGER NOT NULL,
  late INTEGER,
  hour_of_day INTEGER NOT NULL,
  PRIMARY KEY (sid),
  FOREIGN KEY (sid) REFERENCES sessions(sid)
);
DROP VIEW IF EXISTS journey;
CREATE VIEW journey AS
SELECT s.*,o.status,o.minutes,o.zone,o.rid,COALESCE(o.net,0) AS net,
COALESCE(o.discount,0) AS discount,COALESCE(o.gross,0) AS gross
FROM sessions s LEFT JOIN orders o ON s.sid=o.sid;
