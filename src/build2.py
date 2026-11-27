# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, "/home/nurkatleta/Hackathons/MyProject/src")
import pages_a, pages_b

files = [pages_a.homepage(), pages_a.search(), pages_a.results(), pages_a.map_screen(),
         pages_b.details(), pages_b.compare(), pages_b.auth(), pages_b.favorites()]
for f in files:
    p = f"/home/nurkatleta/Hackathons/MyProject/src/pages/{f}"
    print(f, os.path.getsize(p))