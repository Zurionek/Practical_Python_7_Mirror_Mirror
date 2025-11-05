from bs4 import BeautifulSoup
from urllib.parse import urlparse
import requests
import time
import os

MAX_FILE_SIZE = 1024 * 1024
DELAY = 0.25

def has_link(tag):
  return "href" in tag.attrs or "src" in tag.attrs

def get_links(base, html):
  soup = BeautifulSoup(html, "html.parser")
  tags = soup.find_all(has_link)

  links = []
  for t in tags:
    #if "href" in t.attrs:
    #  links.append(t.attrs["href"])

    for attr in ["href", "src"]:
      link = t.attrs.get(attr)
      if link is not None:
        links.append(link)

  final_links = []
  for link in links:
    link = urlparse(link)
    if link.netloc == '':
      #link.netloc = base.netloc
      link = link._replace(netloc=base.netloc)

    if link.scheme == '':
      link = link._replace(scheme=base.scheme)

    if not link.path.startswith("/"):
      new_path = base.path
      # Two cases:
      #   1) base.path: /asdf
      #   2) base.path: /asdf/
      if not new_path.endswith("/"):
        new_path += "/"

      new_path += link.path

      link = link._replace(path=new_path)

    if link.fragment:
      link = link._replace(fragment="")

    final_links.append(link)
  return final_links

def download(url):
  # text/html
  # image/png
  time.sleep(DELAY)
  r = requests.head(url)
  if r.status_code not in range(200, 300):
    # if r.status_code >= 200 and r.status_code < 300:
    # if 200 >= r.status_code > 300:
    return None

  content_length = r.headers.get("content-length")
  if content_length is not None:
    content_length = int(content_length)
    if content_length >= MAX_FILE_SIZE:
      return None

  time.sleep(DELAY)
  r = requests.get(url)
  if r.status_code not in range(200, 300):
    # if r.status_code >= 200 and r.status_code < 300:
    # if 200 >= r.status_code > 300:
    return None

  return r.headers.get("content-type"), r.content

def handle_html(html, links_to_visit, base):
  links = [
    link for link in get_links(base, html) if link.netloc == base.netloc
  ]

  for link in links:
    if link.scheme not in {"http", "https"}:
      continue

    link = link.geturl()
    if link in visited_links:
      #print("Already visited", link)
      continue



    links_to_visit.add(link)


OUTPUT_DIR = "output"
base_url = "https://gynvael.coldwind.pl/?lang=pl&id=803"
base = urlparse(base_url)

print("BASE", base)

visited_links = {}
links_to_visit = set()
links_to_visit.add(base_url)

# text/html ;     charset=utf-8
while links_to_visit:
  link = links_to_visit.pop()
  print("Visiting", link)
  res = download(link)
  if res is None:
    print("Failed!")
    continue

  type, data = res
  visited_links[link] = True

  parsed = urlparse(link)
  if parsed.path == "/" or parsed.path == "":
    src_path = "/index.html"
  else:
    src_path = parsed.path

  dst_dir = OUTPUT_DIR + "/" + os.path.dirname(src_path)
  assert '..' not in dst_dir
  os.makedirs(dst_dir, exist_ok=True)

  dst_file = OUTPUT_DIR + "/" + src_path
  name, ext = os.path.splitext(dst_file)
  dst_file = name + parsed.query.replace("?", "_").replace("&", "_") + ext

  assert '..' not in dst_file
  print(dst_file)
  with open(dst_file, "wb") as f:
    f.write(data)

  if type is None:
    type = "application/octet-stream"

  values = [v.strip() for v in type.split(";")]
  mime_type = values[0]

  if mime_type == "text/html":
    charset = "utf-8"
    for param in values[1:]:
      key, value = param.split("=", 1)
      if key == "charset":
        charset = value

    html = data.decode(charset)
    handle_html(html, links_to_visit, base)
  else:
    ...


  print(len(visited_links), len(links_to_visit))








"""
Problem z parametrami - kolejność może być różna, ale logiczne znaczenie jest
identyczne. Np.:
https://gynvael.coldwind.pl/?blog=1&lang=pl
https://gynvael.coldwind.pl/?lang=pl&blog=1

"""

