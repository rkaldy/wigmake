cart = {
	Id = "12345678-dead-beef",
	Name = "Test",
	StartingLocation = { latitude=50, longitude=16 },
	AllZObjects = {{
		ObjIndex = 1,
		_classname = "ZMedia",
		Resources = {{
			Type = "png", Filename = "media.png"
		}}
	}}
}
print(cart.AllZObjects[1]._classname)
return cart
