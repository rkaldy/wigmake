require "Wherigo"

function setObjects(cart)
	local timer = Wherigo.ZTimer(cart)
	timer.Name = "Timer"

	local item = Wherigo.ZItem(cart)
	item.Name = "Item"
	item.func = function(self)
		print(self.Name)
	end
end
