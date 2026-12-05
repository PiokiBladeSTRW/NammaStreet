from server.app.database import db_handler

db = db_handler()
db.setup_database()

samples = [
    ("Deep pothole near bus stop", "Roads & Footpaths", 12.9266, 77.5190, 10, "BBMP", "", "Near RR Nagar arch", "Roads", "Pending"),
    ("Garbage piling at corner", "Solid Waste & Sanitation", 12.9250, 77.5830, 14, "BBMP", "", "Jayanagar 4th block", "Sanitation", "Escalated"),
    ("Streetlight not working", "Streetlights & Electrical", 12.9352, 77.6245, 22, "BBMP", "", "Koramangala 80ft road", "BESCOM", "In Progress"),
    ("Sewage overflow on main road", "Drainage & Sewage", 12.9698, 77.7500, 35, "BBMP", "", "Whitefield main", "BWSSB", "Pending"),
    ("Road cave-in after rain", "Roads & Footpaths", 12.9355, 77.5140, 10, "BBMP", "", "Fixed yesterday", "Roads", "Resolved"),
    ("Broken footpath slabs", "Roads & Footpaths", 12.9784, 77.6408, 22, "BBMP", "", "Indiranagar 100ft rd", "Roads", "Resolved"),
    ("Burst drinking water pipe", "Water Supply", 12.9141, 77.6412, 22, "BBMP", "", "HSR Sector 2", "BWSSB", "Resolved"),
]

for title, cat, lat, lng, ward, corp, img, desc, dept, status in samples:
    db.add_issue(title, cat, lat, lng, ward, corp, img, desc, dept)

# Update non-Pending statuses
issues = db.get_issues(None, None, None, None, "Oldest")
for issue, sample in zip(issues[-len(samples):], samples):
    if sample[9] != "Pending":
        db.update_status(issue["id"], sample[9])

print("Seeded 7 Bengaluru issues!")