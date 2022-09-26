cart = Wherigo.ZCartridge()
cart.StartingLocation = Wherigo.ZonePoint(50, 16)

local timer = Wherigo.ZTimer(cart)
timer.Name = "Timer"

cart.item = Wherigo.ZItem(cart)
cart.item.Name = "Item"
cart.item.func = function(self)
	return 1896
end

return cart
