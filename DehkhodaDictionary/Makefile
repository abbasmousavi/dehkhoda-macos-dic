#
# Makefile for Dehkhoda Dictionary
#

###########################

DICT_NAME		=	"Dehkhoda Dictionary"
DICT_SRC_PATH		=	Dehkhoda.xml
CSS_PATH		=	Dehkhoda.css
PLIST_PATH		=	DehkhodaInfo.plist

DICT_BUILD_OPTS		=	-s 0

###########################

# Path to Apple's Dictionary Development Kit. Not redistributed — see README.
# Override at the command line if the DDK lives elsewhere, e.g.
#   make build DDK_PATH=/path/to/Dictionary\ Development\ Kit
DDK_PATH		?=	../Dictionary Development Kit
DICT_BUILD_TOOL_BIN	=	$(DDK_PATH)/bin

###########################

DICT_DEV_KIT_OBJ_DIR	=	./objects
export	DICT_DEV_KIT_OBJ_DIR

DESTINATION_FOLDER	=	~/Library/Dictionaries
RM			=	/bin/rm

###########################

all: xml build

xml:
	python3 generate_xml.py

build:
	@if [ ! -x "$(DICT_BUILD_TOOL_BIN)/build_dict.sh" ]; then \
		echo "ERROR: Dictionary Development Kit not found at '$(DDK_PATH)'."; \
		echo "Download it from https://developer.apple.com/download/all/ (Additional Tools for Xcode)"; \
		echo "and place the 'Dictionary Development Kit' folder at the repo root,"; \
		echo "or override with: make build DDK_PATH=/path/to/Dictionary\\ Development\\ Kit"; \
		exit 1; \
	fi
	"$(DICT_BUILD_TOOL_BIN)/build_dict.sh" $(DICT_BUILD_OPTS) $(DICT_NAME) $(DICT_SRC_PATH) $(CSS_PATH) $(PLIST_PATH)
	echo "Done."

install:
	echo "Installing into $(DESTINATION_FOLDER)".
	mkdir -p $(DESTINATION_FOLDER)
	ditto --noextattr --norsrc $(DICT_DEV_KIT_OBJ_DIR)/$(DICT_NAME).dictionary  $(DESTINATION_FOLDER)/$(DICT_NAME).dictionary
	touch $(DESTINATION_FOLDER)
	echo "Done."
	echo "To test the new dictionary, try Dictionary.app."

clean:
	$(RM) -rf $(DICT_DEV_KIT_OBJ_DIR)
	$(RM) -f $(DICT_SRC_PATH)
