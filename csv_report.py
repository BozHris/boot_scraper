import csv


    

def write_csv_report(page_data, filename="report.csv"):
    fieldnames = ["page_url", "h1", "first_paragraph", "outgoing_link_urls", "image_urls"]
    with open(filename, mode="w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for page in page_data.values():
            if page is None:
                continue
            writer.writerow({
                "page_url": page["url"],
                "h1": page["h1"],
                "first_paragraph": page["first_paragraph"],
                "outgoing_link_urls": ";".join(page["outgoing_links"]),
                "image_urls": ";".join(page["image_urls"]), 
            })      
    print(f"CSV report written to {filename}")