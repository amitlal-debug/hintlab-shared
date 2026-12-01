contract AdditionalToken {
    address public admin;
    uint256 public maximumPercentage;
    uint256 public totalTokens;
    mapping(uint256 => uint256) public limitPerYear;

    modifier onlyAdmin {
        require(msg.sender == admin);
        _;
    }

    function mint(address recipient, uint256 amount) onlyAdmin public returns (bool) {
        uint256 currentTime = block.timestamp;
        uint256 currentYear = currentTime / (31536000);

        if(limitPerYear[currentYear] == 0) {
            limitPerYear[currentYear] = totalTokens * (maximumPercentage) / (100);
        }

        return true;
    }
}