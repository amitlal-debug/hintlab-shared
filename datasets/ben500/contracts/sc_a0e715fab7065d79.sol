contract MineralMarket {
    mapping(address => uint) internal userGemBalance;
    mapping(uint256 => address) public gemIdToOwner;

    Gemstone[] public gemstones;
    struct Gemstone {
        uint typeId;
        string gemName;
        uint256 colorCode;
        uint64 lastPolished;
        uint256 gemPrice;
    }
    address public contractOwner;

    modifier onlyOwner() {
        require(msg.sender == contractOwner);
        _;
    }

    function mintGem(uint _type, string _gemName, uint256 _color, bool _isPolished, uint256 _price) onlyOwner external returns (uint) {
        uint64 polishTimestamp = 0;
        if (_isPolished) {
            polishTimestamp = uint64(block.timestamp);
        }

        Gemstone memory newGem = Gemstone({
            typeId : _type,
            gemName : _gemName,
            colorCode : _color,
            lastPolished : polishTimestamp,
            gemPrice : _price
        });

        uint256 gemId = gemstones.push(newGem) - 1;
        return gemId;
    }
}