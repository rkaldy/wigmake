import sys, os, re, subprocess, lupa
import media
from datetime import datetime
from struct import pack


class Compiler:

    def __init__(self, dir, cartFile):
        self.dir = dir
        self.lua = lupa.LuaRuntime()
        self.lua.execute('package.path=package.path..";' + os.path.dirname(__file__) + '/?.lua"')
        self.execLua(os.path.dirname(__file__), "WIGInternal.lua")
        self.lua.execute('require("Wherigo")')
        self.sources = []
        for f in os.listdir(dir):
            if f.endswith(".lua") and f != cartFile:
                self.sources.append(os.path.join(dir, f))
                self.execLua(dir, f)
        self.sources.append(os.path.join(dir, cartFile))
        self.cartridge = self.execLua(dir, cartFile)
        if not self.cartridge:
            raise Exception("Lua scripts in %s don't return any object" % dir)
        self.mediaSet = media.MediaSet(dir, self.cartridge)


    def execLua(self, dir, filename):
        with open(os.path.join(dir, filename), "r") as f:
            try:
                return self.lua.execute(f.read())
            except lupa._lupa.LuaError as e:
                msg = str(e)
                matcher = re.search('\\[string "<python>"\\]:([0-9]+): (.*)', msg)
                if matcher:
                    raise Exception("Lua error in %s, line %s: %s" % (filename, matcher.group(1), matcher.group(2)))
                else:
                    raise Exception("Lua error in %s: %s" % (filename, msg))


    def compile(self):
        self.code = subprocess.check_output(["luac", "-o", "-", os.path.dirname(__file__) + "/req.lua"] + self.sources)


    def loadBuildNr(self):
        try:
            with open(os.path.join(self.dir, "_buildnr"), "r") as f:
                self.buildnr = int(f.read()) + 1
        except FileNotFoundError:
            self.buildnr = 1

    def storeBuildNr(self):
        with open(os.path.join(self.dir, "_buildnr"), "w") as f:
            f.write(str(self.buildnr))


    def writeStr(self, output, s):
        if s:
            output.extend(s.encode())
        output.append(0)

    def write(self):
        if not self.cartridge.StartingLocation:
            raise Exception("No cartridge starting location defined")
        if not self.cartridge.Id:
            raise Exception("No cartridge ID defined")
        
        output = bytearray(b"\x02\x0aCART\x00")
        self.mediaSet.writeMediaTable(output)

        start = self.cartridge.StartingLocation
        creationDate = (datetime.now() - datetime(2004, 2, 10, 1, 0, 0)).total_seconds()
        output.extend(pack("<idddq", 0, start.latitude, start.longitude, 0, int(creationDate)))
        output.extend(pack("<h", self.cartridge.Poster._id if self.cartridge.Poster else -1))
        output.extend(pack("<h", self.cartridge.Icon._id if self.cartridge.Icon else -1))
        self.writeStr(output, self.cartridge.Activity)
        output.extend(bytearray(9))
        
        self.writeStr(output, self.cartridge.Name)
        self.writeStr(output, self.cartridge.Id)
#        output.extend(pack("<q", int(self.cartridge.Id.replace("-", ""), 16)))
        self.writeStr(output, self.cartridge.Description)
        self.writeStr(output, self.cartridge.StartingLocationDescription)

        version = self.cartridge.Version if self.cartridge.Version else "SNAPSHOT"
        self.loadBuildNr()
        version = version + "-" + str(self.buildnr)
        self.writeStr(output, version)
        print("Version: " + version)
        self.storeBuildNr()

        self.writeStr(output, self.cartridge.Author)
        self.writeStr(output, self.cartridge.Company)
        self.writeStr(output, self.cartridge.TargetDevice)
        
        output.append(15)
        output.extend(bytearray(15))
        
        pos = 9 + 6 * (self.mediaSet.size() + 1)
        output[pos:pos+4] = pack("<i", len(output) - pos - 4)

        output[11:15] = pack("<i", len(output))
        output.extend(pack("<i", len(self.code)))
        output.extend(self.code)

        self.mediaSet.write(output)
        return output

