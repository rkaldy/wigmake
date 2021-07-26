require "Wherigo"

function setMedia(cart)
	local png = Wherigo.ZMedia(cart)
	png.Resources = {{ Type="png", Filename="media.png" }}

	local txt = Wherigo.ZMedia(cart)
	txt.Resources = {{ Type="txt", Filename="media.txt" }}
end
