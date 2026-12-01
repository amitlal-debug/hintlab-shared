contract ESSENTIA_PE {
    uint256 public publicEndTime = 0;
    address public contractOwner;

    modifier onlyOwner() {
        require(msg.sender == contractOwner);
        _;
    }

    function emergencyWithdraw(uint256 amountInWei) external onlyOwner returns (bool) {
        require(block.timestamp > publicEndTime);
        require(amountInWei > 0);
        return true;
    }
}