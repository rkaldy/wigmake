require "Wherigo"

cart = Wherigo.ZCartridge()
cart.StartingLocation = Wherigo.ZonePoint(50, 16)
setObjects(cart)
setMedia(cart)

return cart
