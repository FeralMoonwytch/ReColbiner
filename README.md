**The Sims 1 Recolour Combining Tool**

v1.0.0 - Release


Hello Everyone!

Today I re-present to you ReColbiner. It’s out of Beta and I’m calling it a full release, not because it’s perfect, but because neither of us is, or likely ever will be. I’ve ironed out the kinks I can and learned where the limits are. For now I will call it done and retreat to bug fixing and tweaking as issues are reported to me.

![ReColbined items chang their swatch when being placed in Build Mode - Auto Combine in action](1.0.0-Assets/e662c983-7673-4916-9b6c-dda99063cf88.gif)

Basically, it is an external utility tool, like Transmog or FAROut, that you can use to select several separate CC items’ IFF files and combine the data into one Multi-Object file that will cycle through the graphics of the combined objects in game. Giving us proxy-recolour object functionality in the Sims 1.

**Benefits**

Reduced Catalogue Size – No more scrolling through 20 pages to find that chair

Reduces Amount of CC Files – If two files become one file, that’s less files

Less ID Conflicts – It uses only the main file’s ID so overall there will be fewer in game

Folder Size Reduction – Combined files share some data so there’s a small size saving

**My Main Goal**

While the other benefits are a nice by-product, my main and only goal is to make it possible to squeeze in as much CC as humanly possible into my Downloads folder.

I’m sure some of you, like me, have hit the “Download Limit” and don’t take too kindly to that. Whether it’s due to the folder size being 2.5GB, the GUIDs conflicting, or the number of files not being able to exceed 10,000, something stops us from having the ungodly amount of custom furniture pieces we deserve.

After much testing on my own 10,000+ CC items, it seems the limit is tied to the number of GUIDs the game can handle. As a simplified scenario, if you condense 10 single ID objects into 1, you can now fit in 9 new ones! In my own testing, about 15,000 IFF files condensed down into 9,500, and my Downloads folder sits at around 3.2GB with the game running smoothly, where previously I was capped at around 2.7GB. With this, I feel that at least my own personal goal was achieved, just squeezing in one more custom object.

   ___________________________________________________________________________________

**Features**

Combine: Select several recolours and merge them into one Multi-Object file that cycles through the original graphics in game.

Auto Combine: Scans a folder and combines visually similar items with a shared function for you. Similarity and Max Group Files are adjustable in the Help window.

Append: Add more recolours to a Multi made with v1.0.0 or later without recombining everything.

Dynamic Sprite Handling: The little extra objects that appear during animations, like canning station jars and the butter in the butter churn, now show at the right time.

Wide Object Support: Beds, wardrobes, baths and showers, sinks, dining chairs, recliners, fountains, aquariums, hot tubs, lights, counters, phones, sofas, art, doors, fences and awnings.

Thumbnail Preview: Preview your selected files before combining, with multi-tile objects shown as a whole, a tile count (DGRP count), and the same angle the game uses for its catalogue.

Preview Warning Tags: Items that shouldn’t be combined show a red tag (Multi Obj, Multi Gfx, Controller, NPC, Food, Shop, Complex). Sprite Mismatch warns when a file’s dynamic sprites don’t fit the Main File’s.

In-Game Catalogue Swatch Sheet: Combined items get a thumbnail showing every colour option at a glance, so you can spot Multi-Object items while browsing.

Companion Text File: Every combined file gets a text file listing everything that went into it, handy for remembering what’s inside and for moving Main Files out of harm’s way.

Proxy-Functionality: Combine Deco items under a functional Main item and the deco will behave like it. More on this below.

**Bonus Feature – Proxy-Functionality**

I have been combining Deco items with a functional Main item to give the decorative object proxy-functionality. This should probably only be done with single tile items that never had an animation of their own. It won’t give the object any new animation frames, but the Sim’s own animation will play as normal and it will let the Sim use it as if it were the Main object’s type. Think a decorative mixing bowl becoming a food processor, teapots given coffee functionality, previously deco-only plants combined under functional pot-plants so they can be watered, or a bush combined with a toilet so it can also be “watered”.

![ReColbiner - Bonus Feature added functionality to decorative items](1.0.0-Assets/a371ed4c-bdb3-485c-adb9-c0c73babb049.gif)

   ___________________________________________________________________________________

**Known Limitations**

While significant progress has been made, some of the limitations from first release still partially apply.

Objects Resetting Graphics: Items will reset to their base colour when hitting any kind of Error. This is native engine behaviour and I couldn’t find a workaround. Errors pass out of the item file and into the game engine somewhere I can’t go. Maybe in the future, when one of the many Sims 1 Recomps is considered stable, this can be changed.

Household Objects: Most basic household objects are stable, and resets seemed rare in my playtesting. The most common glitch I saw was when two Sims tried to clear the table at once. The second Sim would reset and the table and chairs would revert. If that happens, just pop into Build Mode and flip the object back to the right colour.

Community Lot Objects: Large, complex objects like the Golf Course and Archery Range would revert to their default colour immediately on loading into the lot. I’d appreciate the names of any other problem objects you come across. Mostly I will just be adding them to the Auto Combine block list, since those behaviours mark them as incompatible with combining.

Stacked Objects Change Together: If you stack a combined item on another combined item, they will colour change together.

Build Type Objects: They switch to colour two instantly on placement. This behaviour isn’t item breaking, so I will just call these quirks.

Objects From Different Creators Might Be Incompatible: Just because two objects are both the same size and type doesn’t mean their original object data was the same. A two-piece 1x2 couch might end up with its halves switched back to front, because one creator made the left half the default graphic and the other assigned the right half as default. Stick to combining multi-tile objects that are clearly recolours of each other, or very well matched.

Combined Objects Share Main File Functionality: Combined objects inherit their behavioural data from the Main File. For cloned objects this is no worry, but if you combine slightly different but similar objects they will only have the functionality of the first item in the list. Ensure the file with the special behaviour is the Main File.

Do Not Combine List: Some items are blocked or skipped because they have too many moving parts or hardcoded values: food, shop and gift items, controllers, NPCs, items that already cycle their own graphics, and a few complex objects such as the Fun House items.

Older Multis Can’t Be Appended To: Only Multi-Object files made with v1.0.0 or later can be appended onto.

Don’t Edit Depreciation Values: The original number of graphics and dynamic sprites are now stored in the Initial Depreciation and Daily Depreciation fields of combined items. These fields aren’t used in the animation. Don’t edit these values (with a price editing tool, for example) or the cycling will break.

![Known Error when two sims try to clear the table at the same time in 3x Speed - Resets the table and chair](1.0.0-Assets/c7c13b9a-cb69-45b6-b4e7-f42aab97caf4.gif)

   ___________________________________________________________________________________

**Tester Notes**

ReColbiner will never alter or change your original CC files when combining, it only copies data from within them. It can, however, overwrite them if you give the new file the same name and save it in the same folder.

Append updates the Multi file in place. Make a backup of the Multi first if you want to keep the old version.

Auto Combine is conservative and checks several things before grouping items, but you have less control over the final result than if you combine manually. Use with caution.

Home lots and Downtown lots have survived testing. I have not tested every community lot type.

I suggest keeping the number of recolours in one object reasonable, just to avoid having to cycle through too many colours in game every time you place that item. Auto Combine defaults to 8 files per Multi.

All information here is based on items I have personally managed to test. If you find more errors in other items or item types, please comment them below.

Bug Reporting & Feedback

For anyone that wants to give feedback or share a bug they’ve encountered, any extra information you can provide will help. Screenshot the glitch, tell me which creators’ files you combined, and attach the IFFs if possible so I can recreate it.

Please leave this info in the comments on Patreon so I can keep track of everything in one place.

**Dynamic Sprites**

In the last update I made an incorrect assumption about object animations and overlooked Dynamic Sprites. These are the little extra objects that appear during an animation, like the jars from the canning station or the butter in the butter churn. Some items were showing them at the wrong time, or not showing them at all. Fixing that took a major overhaul of how the chosen graphic is held during the animation cycle. It should now be seamless for every animated object that isn’t on the excluded items list. Excluded items have a red text warning on their thumbnail in the combiner. If you notice any funky behaviour on an item, report it to me and I’ll have a look to see if I can make it compatible.

   ___________________________________________________________________________________
   
**Instructions – Manual Combine**

1. Backup your Downloads folder. Whole thing, make a copy somewhere else, just in case.

2. Select the folder where the CC to combine is located.

3. Choose the save path for your new combined files. It defaults to the folder you’re in. You can create a new folder for your combined items to keep them quarantined from your original CC.

4. Select the items you want to combine from the list. The first item you choose will be the Main File. Hold CTRL to select multiple, or drag down the list.

5. Update the catalogue name and new file name if you want to.

6. Hit Combine – repeat steps 4–6 until all your desired files are combined.

7. From your Downloads folder, you must, at minimum, move out all the files that were Main Files. Your new Multi-Object items have inherited those files’ GUIDs and will conflict with them.

8. Boot the game and test your new objects.

9. To cycle the graphic, re-select and place the object in Build Mode. Once the desired colour is reached, it can be safely moved around in Buy Mode without changing again.

10. Download even more custom content.

   ___________________________________________________________________________________

**Instructions – Auto Combine**

Instead of picking files by hand, select your folder and save path, then hit Auto Combine.

Every file in the folder is checked from the top down. Files that have the same structure and near-identical sprite shapes as an earlier file are treated as its recolours and combined into one Multi-Object file. Items with no recolours in the folder are left alone, and files already made by ReColbiner are skipped. The same notes on Main File GUIDs apply (step 7 above). When it finishes, it reports any files it left alone because their behaviours or dynamic sprites differ.

Auto Combine settings can be found in the Help window and reset to their defaults each time the program is opened:

Similarity (Default 0.85): How closely the sprite shapes must match. 1 = identical shape, lower = more forgiving, 0 = any accepted.

Max Group Files (Default 8 - Max 25): The most files Auto Combine puts into one Multi.

   ___________________________________________________________________________________

**Instructions – Append**

Select the Multi-Object file made by ReColbiner first to assign it as the Main File. The Combine button then changes to Append Files.

Select the new recolours after it that you wish to add into the Multi file. For best results they should be recolours of the same item type the Multi was made from.

Hit Append Files.

The Multi is updated in place. The Save Path, New File Name and Catalogue Name boxes are ignored, and no new file is created. The Multi’s txt file, if there is one, is updated with the new file names.

![Append Demonstration](1.0.0-Assets/70cb9cfd-6873-404a-995c-f0d2cb96ed33.gif)

   ___________________________________________________________________________________
            
**License / Usage Terms**

ReColbiner is and always will be free to download and use. Please don’t pay anyone for it or resell it.

ReColbiner is currently in the process of transitioning to an open-source project on GitHub. I’m working towards making the source code publicly available under the GNU General Public License v3.0 (GPL-3.0), allowing the community to explore, learn from, modify and build upon the tool.

For any updated unpublished source code the following guidelines apply:

You’re welcome to download and use ReColbiner for personal and commercial purposes.

Please don’t repackage or re-host the official releases elsewhere. Link back to the Patreon page instead, so everyone can access the latest version and bug fixes.

Any objects or custom content (CC) files you create using ReColbiner are entirely yours to share, sell (if that’s your thing), or use however you like. These guidelines apply to the tool itself, not the content you create with it.

Once the source code is available on GitHub, the GPL-3.0 licence will apply, allowing anyone to reuse portions of the code, fork the project, make modifications and distribute their own versions, provided they follow the terms of the licence.

Thanks for your interest in ReColbiner and for supporting its development!

Coded with AI assistance.

   ___________________________________________________________________________________

All custom content objects used for staging in this post are by Ferndale Sims

All information here is based on items I have personally managed to test. If you find more errors in other items not mentioned or item types please comment them below.

Patreon: https://www.patreon.com/cw/FeralMoonwytch

YouTube: https://www.youtube.com/@FeralMoonwytch


