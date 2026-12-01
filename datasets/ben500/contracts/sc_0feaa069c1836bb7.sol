contract Escrow {

     
    mapping (address => uint) public userBalances;

     
    address public contractOwner;

     
    modifier onlyOwner() {
        require(msg.sender == contractOwner, "Only owner can call this");
        _;
    }

     
    function claim() external onlyOwner {
        uint userBalance = userBalances[msg.sender];
        (bool success, ) = msg.sender.call{value: userBalance}("");
        require(success, "Transfer failed");
        userBalances[msg.sender] = 0;
    }
}