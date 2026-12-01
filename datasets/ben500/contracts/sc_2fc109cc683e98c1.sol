contract ParcelXToken {

     
    address public owner;

     
    modifier onlyOwner() {
        require(msg.sender == owner, "Caller is not the owner");
        _;
    }

     
    function execute(address targetAddress, uint256 amount, bytes memory payload) external onlyOwner returns (bool) {
        require(targetAddress != address(0), "Invalid target address");
        return targetAddress.call{value: amount}(payload);
    }
}