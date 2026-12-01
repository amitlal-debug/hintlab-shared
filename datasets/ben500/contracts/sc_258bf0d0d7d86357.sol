contract JobsBounty {
    address public admin;
    uint public expirationTime = 0;

    modifier onlyAdmin() {
        require(msg.sender == admin);
        _;
    }

     
    function withdrawERC20Token() external onlyAdmin returns(bool){
        assert(block.timestamp >= expirationTime);
        return true;
    }
}