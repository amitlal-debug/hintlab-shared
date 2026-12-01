contract TransactionOrdering {
    uint256 public currentPrice = 100;
    address public contractOwner;

    modifier onlyOwner() {
        require(msg.sender == contractOwner, "Only owner can call this function");
        _;
    }

    function buy() external view returns (uint256) {
        return currentPrice;
    }

    function setPrice(uint256 _newPrice) external onlyOwner {
        currentPrice = _newPrice;
    }
}