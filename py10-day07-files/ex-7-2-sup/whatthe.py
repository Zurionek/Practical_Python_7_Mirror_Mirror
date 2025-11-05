import hashlib
from bs4 import BeautifulSoup

hashes =[
"a089270cf8885f7708217f3b0d5e0dfea3bd20f453206d69152e7087e49da710",
"60694ade51c5dab750f2254861d355050ec67fc5a1a3d0ede3020b93747bf93f",
"eb81cb469b3c5ab17375b82f27bbfb11c19c929fcf506158aebf6921366ebefe",
"7f415ab5ea23db8f6eeefc85aa9200daff69b0a0b21e8ee75c31b8926ff4b9e4",
"a0c683bb3a39a0f4cb7c03f33a01b4dc61f4e98c05cd3680ab24189502fba8b3",
"5f16027d0fb8c6c5149cbc5ab34199db98298bfc754f3458f2dd8215fee113bb",
"88859b8592ae10ef2cbc9a815bfde74ce531335babef5a558ccfe8af6079f0aa",
"eeb421725c5c356e60b3844a4f0261b9de095353e1cb1764074531c98ac5d3a6",
"e1b92ea9d45c8796aa3b5d032c12038f3298fb8654dd2ab0649ade673b972c70"
]

flag_fragments = {}

with open("whatthe.html", "r", encoding = "utf-8") as file:
    soup = BeautifulSoup(file,"html.parser")

for parent_tag in soup.find_all(True): #Check all the tags and see if they have attributes
    if not parent_tag.attrs:
        continue

    for parent_attr_value in parent_tag.attrs.values():
        value_str = str(parent_attr_value)

        h = hashlib.sha256(value_str.encode("utf-8")).hexdigest()

        if h in hashes:
            children_tags = [child for child in parent_tag.contents if child.name is not None]
            if not children_tags:
                continue

            last_child = children_tags[-1]

            if last_child.attrs:
                fragment = list(last_child.attrs.values())[0]

                index = hashes.index(h)
                flag_fragments[index] = fragment

final_flag = "".join(flag_fragments.values())
print(final_flag)