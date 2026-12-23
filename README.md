The Sims 1 Recolour Combining Tool
Creator profile picture
FeralMoonwytch
24 July

ReColbiner - Version 0.0.1-Beta


Hello Everyone!

Today I present to you ReColbiner - The Sims 1 Recolour Combining Tool.

This is the first release and it is in super Beta girls and boys, so test at the risk of hijinks and shenanigans.

Basically, it is an external utility tool that you can use to select several separate CC items' IFF files and combine the data into one Multi-Object file that will cycle through the graphics of the combined objects in game. Giving us proxy-recolour object functionality in the Sims 1.


Benefits

Reduced Catalogue Size – No more scrolling through 20 pages to find that chair

Reduces Amount of CC Files – If two files become one file, that's less files

Less ID Conflicts – It uses only the main file's ID so overall there will be fewer in game

Folder Size Reduction – Combined files share some data so there's a small size saving


My Main Goal

While the other benefits are a nice by-product, my main and only goal is to make it possible to squeeze in as much CC as humanly possible into my Downloads folder.

I'm sure some of you, like me, have hit the "Download Limit" and don't take too kindly to that. Whether it's due to the folder size being 2.5GB, the GUIDs conflicting, or the number of files not being able to exceed 10,000, something stops us from having the ungodly amount of custom furniture pieces we deserve.

So, if that sounds like you, I'd greatly appreciate your help in testing if this could be a possible fix. If GUIDs are the problem, we'll cut them in half so we can fit twice as much in. If you find it helps, let me know and we might find out what the true limiter really is.


Known Limitations

Not All Object Types Supported - At present, anything that animates or already has multiple graphical states within its file cannot be combined. Think bins that fill up, beds that have made and unmade states, counters that have basic and corner pieces, even dining chairs that get tucked in as you eat. If it moves, has moving parts, or changes its look at any time during gameplay, it's not for us yet.

For now, the safest objects to combine are static, one-tile objects (end tables, statues, bushes, etc.). Anything of a single tile that never moves or changes should be safe. Static multi-tiled objects can be safe if they were clones of one another or have compatible object data.

Objects From Different Creators Might Be Incompatible To Combine - Just because two objects are both the same size and type (two different 3x3 rugs, etc.) doesn't mean their original object data was the same. A two-piece 1x2 couch might end up with its halves switched back to front, because one creator made the left half the default graphic and the other assigned the right half as default.

For now, stick to combining multi-tile objects that are clearly recolours of each other, or very well matched. Either multiple colours from the same creator that are obviously clones, or base game object recolours from several creators, should be safe, as you can assume they were cloned from the same base game object and have identical data inside, with only the sprite changing.

Combined Object Share Main File Functionality - Combined objects now inherit their behavioural data from the Main File. For cloned objects this is no worry as they would have already had identical behavioural data, but if you combine slightly different but similar objects they will only have the functionality of the first item in the list.

For now, it should only matter in edge cases where some objects behave differently. For example, I have a Barrel End Table that stacks on itself, if I combine it with another end table it would inherit the basic end table behaviour and not stack anymore. Ensure the file with the special behaviour is the Main File or only combine it with clones that already share that behaviour.

Cycling Graphics - As graphics cycle on user placement, they would switch instantly to the second graphic and change every time you moved them in Buy Mode if graphic cycling was active there.

For now, the workaround for this was making graphics cycle only in Build Mode (discovery thanks to Simmer-Al at Mod the Sims).

No Append Function – There is presently no way to add another recolour to an already combined Multiple-Object file. Attempting to do so will cause the program to think the multi file is just one object and create a new two object file with what you are trying to append, it will either cycle through only two graphics or just not work at all.

For now, if you combined five files but wish you had combined six you will need to delete the previously multi file and start again from step 4 of the instructions, recombining all six files in one go.


Bugs

Objects Resetting Graphics – Anything the game does to trigger the item to reset back to its default graphic will cause it to switch back to the first graphic in the list. If you notice your object has changed colour while you play, that might be the cause.

Stacked Objects Change Together – If you have a combined vase on top of a combined end table and you swatch-change the end table, the vase will cycle with it.

Graphical Glitches – Combining any currently unsupported object types or combinations will result in a graphically jumbled item.

Build Type Objects – They can be combined, but be aware they switch graphic instantly on placement due to the game already being in Build Mode. Pick them back up and cycle back to graphic one, just like any other object.


Tester Notes

ReColbiner will never alter or change your original CC files, it only copies data from within them.

It can, however, overwrite them if you give the new file the same name and save it in the same folder.

There is no hard limit coded into the tool as to how many objects you can combine. I would suggest limiting it to ten recolours in one object, just to avoid having to cycle through to many colours in game every time you place that item.

I have not tested all community lots. Home lots and Downtown lots so far have survived testing. On re-load, all objects kept their correct colour, time will tell if this holds true for all lot types.

I will continue to work on this, add features, and fix bugs, so any data you can provide from your tests would be greatly appreciated.

Planned future features currently include overcoming as many of the limitations as possible and maybe adding a preference setting so users can set Downloads as their default folder and choose a more permanent save path.


Feedback & Bugs

For anyone that wants to give feedback or share a bug they've encountered, any extra information you can provide will help. Screenshot the glitch, tell me which creators' files you combined, and attach the IFFs if possible so I can recreate it.

Please leave this info in the comments here on Patreon so I can keep track of everything in one place.


Instructions

Backup your Downloads folder. Whole thing, make a copy somewhere else, just in case.

Select the folder where the CC to combine is located.

Choose the save path for your new combined files. It defaults to the folder you're in. I recommend creating a whole new folder for your newly combined items so you can keep them quarantined and avoid overwriting any of your original CC.

Select the items you want to combine from the list. The first item you choose will be the Main File. Hold CTRL to select multiple, or drag down the list.

Update the catalogue name and new file name if you want to.

Hit Combine – repeat steps 4–6 until all your desired files are combined.

From your Downloads folder you must, at minimum, move out all the files that were Main Files. Your new Multi-Object items have inherited those files' GUIDs and will conflict with them.

Boot the game and test your new objects.

To cycle the graphic, re-select and place the object in Build Mode. Once the desired colour is reached, it can be safely moved around in Buy Mode without changing again.

Download even more custom content.


License / Usage Terms

ReColbiner is and always will be free to download and use. Please don't pay anyone for it or resell it.

ReColbiner is currently in the process of transitioning to an open-source project on GitHub. I'm working towards making the source code publicly available under the GNU General Public License v3.0 (GPL-3.0), allowing the community to explore, learn from, modify and build upon the tool.

For any updated unpublished source code the following guidelines apply:

You're welcome to download and use ReColbiner for personal and commercial purposes.

Please don't repackage or re-host the official releases elsewhere. Link back to this Patreon page instead, so everyone can access the latest version and bug fixes.

Any objects or custom content (CC) files you create using ReColbiner are entirely yours to share, sell (if that's your thing), or use however you like. These guidelines apply to the tool itself, not the content you create with it.

Once the source code is available on GitHub, the GPL-3.0 licence will apply, allowing anyone to reuse portions of the code, fork the project, make modifications and distribute their own versions, provided they follow the terms of the licence.

Thanks for your interest in ReColbiner and for supporting its development!

Coded with AI assistance.

https://github.com/FeralMoonwytch/ReColbiner

Special thanks to Simmer-Al on MTS and Aponee for all their research on colour-changing objects, everyone who ever contributed to the SimsTek IFF Wiki, DnfJeff on GitHub for the great idea to make a tool for this so I didn't have to alter every object by hand, and my cool Uncle for buying me The Sims 25 years ago. Custom Content used in testing images belongs to Ferndale Sims.

https://www.patreon.com/cw/FeralMoonwytch
